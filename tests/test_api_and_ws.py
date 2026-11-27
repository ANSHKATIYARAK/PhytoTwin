"""End-to-end API & WebSocket integration tests for PhytoTwin FastAPI server."""

from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np
from fastapi.testclient import TestClient

from app.main import create_app


def _seed_tmp_dataset(root: Path) -> None:
    for scen, col in [
        ("healthy", (35, 165, 35)),
        ("co2_calcium_lock", (25, 165, 220)),
        ("ec_drift", (35, 165, 35)),
        ("hypoxia", (35, 180, 180)),
        ("drought", (30, 150, 190)),
    ]:
        d = root / scen
        d.mkdir(parents=True, exist_ok=True)
        img = np.full((320, 420, 3), 25, dtype=np.uint8)
        cv2.circle(img, (210, 160), 100, (35, 165, 35), -1)
        cv2.circle(img, (210, 160), 35, col, -1)
        cv2.imwrite(str(d / "frame_00.jpg"), img)


def test_fastapi_endpoints_blackout_and_fault_workflow(tmp_path: Path) -> None:
    ds_root = tmp_path / "dataset"
    _seed_tmp_dataset(ds_root)
    app = create_app(db_path=tmp_path / "api_test.db", dataset_root=ds_root, start_loop=False)

    with TestClient(app) as client:
        r_html = client.get("/")
        assert r_html.status_code == 200
        assert "PhytoTwin Mission Control" in r_html.text

        r_state = client.get("/api/state")
        assert r_state.status_code == 200
        st = r_state.json()
        assert {"telemetry", "cv", "diagnostics", "queue_stats", "growth_history"} <= st.keys()

        # Frame endpoints return valid JPEG bytes
        assert client.get("/api/frame/raw").headers["content-type"] == "image/jpeg"
        assert client.get("/api/frame/overlay").headers["content-type"] == "image/jpeg"

        # Blackout toggle + packet accumulation + restore replay
        assert client.post("/toggle_link").json()["link_online"] is False
        client.post("/inject_fault/co2_calcium_lock")
        st_ca = client.get("/api/state").json()
        assert st_ca["diagnostics"]["code"] == "HIGH_CO2_CALCIUM_LOCK"

        # Restore link and cycle through remaining fault modes + packet inspection
        assert client.post("/toggle_link").json()["link_online"] is True
        for f_name, expected_code in [
            ("hypoxia", "ROOT_HYPOXIA"),
            ("drought", "SUBSTRATE_DROUGHT"),
            ("ec_flatline", "PROBE_FOULING_FAULT"),
            ("salinity", "OSMOTIC_SALINITY"),
        ]:
            if f_name == "ec_flatline":
                # Reset healthy baseline and run 10 ticks so flatline variance detector locks
                client.post("/inject_fault/reset")
                for _ in range(3):
                    app.state.runtime.step_once()
                client.post(f"/inject_fault/{f_name}")
                for _ in range(10):
                    st_f = app.state.runtime.step_once()
            else:
                st_f = client.post(f"/inject_fault/{f_name}").json()["state"]
                if f_name == "salinity":
                    st_f = app.state.runtime.step_once()
            assert st_f["diagnostics"]["code"] == expected_code

        res_reset = client.post("/inject_fault/reset").json()
        assert res_reset["injected"] == "reset"

        # Verify packet inspector endpoint on real compressed packets
        packets = res_reset["state"]["packet_queue"]
        assert packets
        first_pkt = packets[0]
        assert first_pkt["compressed_bytes"] < 1024
        inspected = client.get(f"/api/packet/{first_pkt['id']}")
        assert inspected.status_code == 200
        assert "decompressed_json" in inspected.json()

        # Mode switch verification
        r_mode = client.post(
            "/api/mode",
            json={"cultivation_mode": "hydroponic_soilless", "time_lapse_speed": "6h_per_tick"},
        )
        assert r_mode.status_code == 200
        assert r_mode.json()["cultivation_mode"] == "hydroponic_soilless"

        # WebSocket initial state delivery
        with client.websocket_connect("/ws") as ws:
            ws_msg = ws.receive_json()
            assert "telemetry" in ws_msg
            assert "diagnostics" in ws_msg
