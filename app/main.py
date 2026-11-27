"""FastAPI Edge Gateway, Two-Loop Runtime, and Mission Control API for PhytoTwin."""

from __future__ import annotations

import asyncio
import json
from contextlib import asynccontextmanager, suppress
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Literal, Optional, Set

from fastapi import FastAPI, HTTPException, Response, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from .config import CultivationMode, Settings, VisionMode
from .cv_pipeline import EdgeVisionPipeline
from .database import EdgeDatabase
from .diagnostics import DiagnosticEngine
from .hardware import SerialSensorBridge
from .telemetry import BiophysicalTwinSimulator, compress_packet, decompress_packet


class ModeUpdateRequest(BaseModel):
    cultivation_mode: Optional[CultivationMode] = None
    vision_mode: Optional[VisionMode] = None
    time_lapse_speed: Optional[Literal["1x", "6h_per_tick"]] = None
    hardware_enabled: Optional[bool] = None
    serial_port: Optional[str] = None


class EdgeRuntime:
    """Encapsulates Loop 1 (1 Hz offline edge) and Loop 2 (delay-tolerant remote sync)."""

    def __init__(
        self,
        db_path: Optional[Path] = None,
        dataset_root: Optional[Path] = None,
    ) -> None:
        settings = Settings()
        self.db = EdgeDatabase(db_path=db_path or settings.DB_PATH)
        self.sim = BiophysicalTwinSimulator(cultivation_mode=settings.CULTIVATION_MODE)
        self.cv = EdgeVisionPipeline(dataset_root=dataset_root)
        self.hw = SerialSensorBridge()

        history = self.db.fetch_growth_history()
        last_row = history[-1] if history else {}
        self.diag = DiagnosticEngine(
            init_psa_cm2=float(last_row.get("psa_observed_cm2", 105.0)),
            init_gdd_cum=float(last_row.get("gdd_cum", 217.0)),
            init_dli_cum=float(last_row.get("dli_cum", 230.0)),
        )

        self.link_online: bool = True
        self.time_lapse_speed: Literal["1x", "6h_per_tick"] = "1x"
        self.sync_cadence_ticks: int = settings.SYNC_CADENCE_TICKS
        self.packet_seq: int = self.db.queue_stats()["total_packets"]
        self.simulated_day: int = len(history) if history else 14
        self._ticks_in_sim_day: int = 0
        self._last_diag_code: str = "NOMINAL"
        self.latest_state: Dict[str, Any] = {}

    def step_once(self) -> Dict[str, Any]:
        """Execute one deterministic cycle of Loop 1 (+ Loop 2 when scheduled)."""
        dt_days = 0.25 if self.time_lapse_speed == "6h_per_tick" else (1.0 / 86400.0)

        telemetry_data = self.sim.read_current(apply_hardware=self.hw.enabled)
        cv_data = self.cv.process_frame(time_step_days=dt_days)
        diag_data = self.diag.run_all(telemetry_data, cv_data, dt_days=dt_days)

        ts = telemetry_data["timestamp"]
        tick = telemetry_data["tick"]

        # Persist Loop 1 telemetry record locally (100% blackout immune)
        self.db.insert_telemetry(
            tick=tick,
            ts=ts,
            cultivation_mode=self.sim.cultivation_mode,
            fault_mode=self.sim.fault,
            payload={"telemetry": telemetry_data, "cv": cv_data, "diagnostics": diag_data},
        )

        # Log significant diagnostic state transitions & forward closed-loop actuator command
        if diag_data["code"] != self._last_diag_code:
            self._last_diag_code = diag_data["code"]
            self.db.log_event(
                category="DIAGNOSIS",
                severity=diag_data["severity"],
                message=diag_data["diagnosis"],
                details={"explanation": diag_data["explanation"], "actuator": diag_data["actuator_command"]},
            )
            self.hw.dispatch_actuator(diag_data["actuator_command"])

        # Advance accelerated dual-clock growth history every 4 accelerated ticks (1 sim day)
        if self.time_lapse_speed == "6h_per_tick":
            self._ticks_in_sim_day += 1
            if self._ticks_in_sim_day >= 4:
                self._ticks_in_sim_day = 0
                self.simulated_day += 1
                harv = diag_data["harvest"]
                self.db.upsert_growth_day(
                    day=self.simulated_day,
                    ts=datetime.now(timezone.utc).date().isoformat(),
                    gdd_cum=harv["gdd_cum"],
                    dli_cum=harv["dli_cum"],
                    psa_expected_cm2=harv["psa_kalman_cm2"],
                    psa_observed_cm2=cv_data["psa_cm2"] or harv["psa_kalman_cm2"],
                    biomass_est_g=harv["projected_biomass_g"],
                )

        # Loop 2 — Slow compressed telemetry sync (never transmits raw camera frames)
        if tick % self.sync_cadence_ticks == 0:
            self.packet_seq += 1
            compact_summary = {
                "seq": self.packet_seq,
                "ts": ts,
                "mode": self.sim.cultivation_mode,
                "t": {
                    "vwc": telemetry_data["vwc_pct"],
                    "do": telemetry_data["do_mg_l"],
                    "ec_raw": telemetry_data["ec_ms_cm"],
                    "ec_kal": diag_data["ec_soft_estimate"],
                    "ph": telemetry_data["ph"],
                    "vpd": telemetry_data["vpd_kpa"],
                    "et0": telemetry_data["et0_mm_day"],
                    "co2": telemetry_data["co2_ppm"],
                    "cwsi": telemetry_data["cwsi"],
                    "fv": telemetry_data["fv_fm"],
                },
                "cv": {
                    "psa": cv_data["psa_cm2"],
                    "gr": cv_data["growth_rate_cm2_day"],
                    "in": cv_data["inner_stress_idx"],
                    "out": cv_data["outer_stress_idx"],
                },
                "dx": {
                    "c": diag_data["code"],
                    "tr": diag_data["probe_trust_pct"],
                    "eta": diag_data["harvest"]["days_to_harvest"],
                    "bio": diag_data["harvest"]["projected_biomass_g"],
                },
            }
            comp = compress_packet(compact_summary)
            self.db.insert_sync_packet(
                {
                    "seq": self.packet_seq,
                    "ts": ts,
                    "payload_b64": comp["payload_b64"],
                    "raw_bytes": comp["raw_bytes"],
                    "compressed_bytes": comp["compressed_bytes"],
                    "compression_ratio": comp["compression_ratio"],
                    "summary_json": json.dumps(compact_summary, separators=(",", ":")),
                    "synced": self.link_online,
                }
            )

        # Replay queued backlog chronologically FIFO whenever link is online
        if self.link_online:
            replayed = self.db.replay_next_batch(batch_size=4)
            if replayed > 0:
                self.db.log_event(
                    category="SYNC_REPLAY",
                    severity="INFO",
                    message=f"Flushed {replayed} queued packet(s) FIFO over restored link",
                    details={"replayed": replayed},
                )

        self.latest_state = {
            "timestamp": ts,
            "tick": tick,
            "link_online": self.link_online,
            "cultivation_mode": self.sim.cultivation_mode,
            "vision_mode": self.cv.mode,
            "time_lapse_speed": self.time_lapse_speed,
            "fault_active": self.sim.fault,
            "hardware_status": self.hw.status(),
            "telemetry": telemetry_data,
            "cv": cv_data,
            "diagnostics": diag_data,
            "queue_stats": self.db.queue_stats(),
            "packet_queue": self.db.fetch_recent_packets(limit=18),
            "growth_history": self.db.fetch_growth_history(),
            "events": self.db.fetch_recent_events(limit=16),
        }
        return self.latest_state

    def toggle_link(self) -> bool:
        self.link_online = not self.link_online
        self.db.log_event(
            category="LINK",
            severity="WARNING" if not self.link_online else "INFO",
            message="Communication BLACKOUT engaged — Loop 1 edge diagnostics & SQLite buffering active"
            if not self.link_online
            else "Remote link RESTORED — initiating chronological FIFO backlog sync",
            details={"link_online": self.link_online, "queued": self.db.queue_stats()["queued_count"]},
        )
        if self.latest_state:
            self.latest_state["link_online"] = self.link_online
            self.latest_state["events"] = self.db.fetch_recent_events(limit=16)
        return self.link_online

    def inject_fault(self, fault_name: str) -> Dict[str, Any]:
        active = self.sim.set_fault(fault_name)
        scenario = self.cv.set_fault(fault_name)
        if active is None:
            self.diag.reset_probes()
        self.db.log_event(
            category="FAULT_CONTROL",
            severity="WARNING" if active else "INFO",
            message=f"Fault scenario activated: {active}" if active else "System reset to Healthy baseline",
            details={"fault": active, "cv_scenario": scenario},
        )
        return self.step_once()


def create_app(
    db_path: Optional[Path] = None,
    dataset_root: Optional[Path] = None,
    start_loop: bool = True,
) -> FastAPI:
    """Create configured FastAPI application with isolated EdgeRuntime."""
    ui_path = Path(__file__).resolve().parent / "ui"
    runtime = EdgeRuntime(db_path=db_path, dataset_root=dataset_root)
    ws_clients: Set[WebSocket] = set()

    async def _edge_loop() -> None:
        tick_sleep = Settings().EDGE_TICK_SECONDS
        while True:
            state = runtime.step_once()
            if ws_clients:
                payload = json.dumps(state)
                dead = []
                for client in list(ws_clients):
                    try:
                        await client.send_text(payload)
                    except Exception:
                        dead.append(client)
                for client in dead:
                    ws_clients.discard(client)
            await asyncio.sleep(tick_sleep)

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        runtime.step_once()
        task: Optional[asyncio.Task[None]] = None
        if start_loop:
            task = asyncio.create_task(_edge_loop())
        try:
            yield
        finally:
            if task is not None:
                task.cancel()
                with suppress(asyncio.CancelledError):
                    await task
            runtime.hw.set_enabled(False)
            runtime.db.close()

    application = FastAPI(title="PhytoTwin Edge-to-Remote Digital Twin", version="1.0.0", lifespan=lifespan)
    application.state.runtime = runtime
    application.mount("/static", StaticFiles(directory=ui_path), name="static")

    @application.get("/", response_class=HTMLResponse)
    async def get_root() -> HTMLResponse:
        return HTMLResponse((ui_path / "index.html").read_text(encoding="utf-8"))

    @application.get("/api/state")
    async def get_state() -> Dict[str, Any]:
        if not runtime.latest_state:
            return runtime.step_once()
        return runtime.latest_state

    @application.get("/api/frame/{kind}")
    async def get_frame(kind: Literal["raw", "overlay"]) -> Response:
        data = runtime.cv.get_frame_bytes(kind)
        if data is None:
            runtime.step_once()
            data = runtime.cv.get_frame_bytes(kind)
        if data is None:
            raise HTTPException(status_code=404, detail="Frame not available")
        return Response(content=data, media_type="image/jpeg", headers={"Cache-Control": "no-store"})

    @application.get("/api/growth_history")
    async def get_growth_history() -> Dict[str, Any]:
        return {"history": runtime.db.fetch_growth_history()}

    @application.get("/api/packet/{packet_id}")
    async def inspect_packet(packet_id: int) -> Dict[str, Any]:
        packets = runtime.db.fetch_recent_packets(limit=50)
        for pkt in packets:
            if pkt["id"] == packet_id:
                return {
                    "id": pkt["id"],
                    "seq": pkt["seq"],
                    "raw_bytes": pkt["raw_bytes"],
                    "compressed_bytes": pkt["compressed_bytes"],
                    "compression_ratio": pkt["compression_ratio"],
                    "payload_b64_preview": pkt["payload_b64"][:120] + "...",
                    "decompressed_json": decompress_packet(pkt["payload_b64"]),
                }
        raise HTTPException(status_code=404, detail="Packet not found")

    @application.post("/toggle_link")
    async def toggle_link() -> Dict[str, Any]:
        online = runtime.toggle_link()
        return {"link_online": online, "queue_stats": runtime.db.queue_stats()}

    @application.post("/inject_fault/{fault_name}")
    async def inject_fault(fault_name: str) -> Dict[str, Any]:
        allowed = {"co2_calcium_lock", "ec_drift", "ec_flatline", "hypoxia", "drought", "salinity", "reset"}
        if fault_name not in allowed:
            raise HTTPException(status_code=400, detail=f"Unsupported fault '{fault_name}'")
        state = runtime.inject_fault(fault_name)
        return {"injected": fault_name, "diagnosis": state["diagnostics"]["diagnosis"], "state": state}

    @application.post("/api/mode")
    async def update_mode(req: ModeUpdateRequest) -> Dict[str, Any]:
        if req.cultivation_mode is not None:
            runtime.sim.set_cultivation_mode(req.cultivation_mode)
        if req.vision_mode is not None:
            runtime.cv.set_mode(req.vision_mode)
        if req.time_lapse_speed is not None:
            runtime.time_lapse_speed = req.time_lapse_speed
        if req.hardware_enabled is not None:
            runtime.hw.set_enabled(req.hardware_enabled, port=req.serial_port)
        elif req.serial_port is not None:
            runtime.hw.port = req.serial_port
        state = runtime.step_once()
        return {
            "cultivation_mode": state["cultivation_mode"],
            "vision_mode": state["vision_mode"],
            "time_lapse_speed": state["time_lapse_speed"],
            "hardware_status": state["hardware_status"],
        }

    @application.websocket("/ws")
    async def websocket_endpoint(ws: WebSocket) -> None:
        await ws.accept()
        ws_clients.add(ws)
        try:
            if not runtime.latest_state:
                runtime.step_once()
            await ws.send_text(json.dumps(runtime.latest_state))
            while True:
                # Keep socket open cleanly; periodic state push happens in _edge_loop
                # or immediately when client sends ping
                await ws.receive_text()
                await ws.send_text(json.dumps(runtime.latest_state))
        except WebSocketDisconnect:
            ws_clients.discard(ws)

    return application


app = create_app()
