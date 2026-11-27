"""Biophysical telemetry engine, ESP32 channel fusion, and zlib packet compressor.

Models coupled plant-microclimate-rootzone trajectories in ``substrate_soil`` and
``hydroponic_soilless`` modes, blends physical ESP32 channels with explicit per-channel
provenance badges, and compresses Loop 2 state snapshots below 1 KB via zlib + base64.
"""

from __future__ import annotations

import base64
import json
import math
import random
import zlib
from datetime import datetime, timezone
from typing import Any, Dict, List, Literal, Optional

from . import hardware
from .config import CultivationMode, Settings
from .physics import (
    compute_cwsi,
    compute_dli_mol,
    compute_leaf_vpd_kpa,
    compute_vpd_kpa,
    penman_monteith_et0_mm_day,
)

FaultType = Optional[
    Literal[
        "co2_calcium_lock",
        "ec_drift",
        "ec_flatline",
        "hypoxia",
        "drought",
        "salinity",
        "reset",
    ]
]


class BiophysicalTwinSimulator:
    """Coupled biophysical chamber & root-zone simulator with explicit fault overrides."""

    def __init__(self, cultivation_mode: Optional[CultivationMode] = None, seed: int = 42) -> None:
        self._rng = random.Random(seed)
        self.cultivation_mode: CultivationMode = cultivation_mode or Settings().CULTIVATION_MODE
        self.fault: Optional[str] = None
        self.tick: int = 0
        self._ec_drift_offset: float = 0.0
        self._flatline_ec_value: Optional[float] = None
        self.time_lapse_accelerated: bool = False

    def set_cultivation_mode(self, mode: CultivationMode) -> None:
        if mode in ("substrate_soil", "hydroponic_soilless"):
            self.cultivation_mode = mode

    def set_fault(self, fault_name: Optional[str]) -> Optional[str]:
        """Set or reset an experimental fault regime."""
        if fault_name in (None, "", "reset", "healthy", "nominal"):
            self.fault = None
            self._ec_drift_offset = 0.0
            self._flatline_ec_value = None
        elif fault_name in {"co2_calcium_lock", "ec_drift", "ec_flatline", "hypoxia", "drought", "salinity"}:
            if fault_name != self.fault:
                self._ec_drift_offset = 0.0
                self._flatline_ec_value = None
            self.fault = fault_name
        return self.fault

    def _noise(self, sigma: float) -> float:
        return self._rng.gauss(0.0, sigma)

    def read_current(self, apply_hardware: bool = True) -> Dict[str, Any]:
        """Return a coupled multi-modal telemetry snapshot with channel provenance."""
        self.tick += 1
        phase = self.tick * 0.08

        # Nominal healthy environment
        temp_air = 22.4 + 0.5 * math.sin(phase) + self._noise(0.08)
        rh = 62.0 + 1.5 * math.cos(phase * 0.7) + self._noise(0.4)
        ppfd = 460.0 + 12.0 * math.sin(phase * 0.5) + self._noise(3.0)
        co2 = 620.0 + 15.0 * math.sin(phase) + self._noise(4.0)

        vwc = 52.0 + 1.2 * math.sin(phase * 0.4) + self._noise(0.3) if self.cultivation_mode == "substrate_soil" else 100.0
        do = 7.6 + 0.15 * math.cos(phase) + self._noise(0.05)
        ec = 1.98 + 0.03 * math.sin(phase * 0.6) + self._noise(0.015)
        ph = 6.02 + 0.04 * math.sin(phase * 0.3) + self._noise(0.01)
        no3 = 158.0 + 4.0 * math.sin(phase) + self._noise(1.2)
        ca = 148.0 + 3.0 * math.cos(phase) + self._noise(1.0)
        temp_root = 20.6 + 0.25 * math.sin(phase * 0.5) + self._noise(0.05)

        fv_fm = 0.805 + self._noise(0.004)
        stem_strain = 2.4 + 0.4 * math.sin(phase) + self._noise(0.25)
        # Healthy transpiring canopy cools slightly below air temperature
        temp_canopy = temp_air - 0.85 + self._noise(0.05)

        override_channels: List[str] = []

        if self.fault == "co2_calcium_lock":
            co2 = 1440.0 + self._noise(18.0)
            rh = 89.0 + self._noise(0.5)  # naturally drives VPD < 0.40 kPa via Tetens!
            ec = 2.02 + self._noise(0.02)  # nominal tank EC (crucial contrast!)
            temp_canopy = temp_air + 0.62 + self._noise(0.04)  # stomatal closure -> CWSI ~0.36
            fv_fm = 0.775 + self._noise(0.004)
            stem_strain = 1.8 + self._noise(0.2)
            override_channels.extend(["co2_ppm", "rh_pct", "vpd_kpa", "temp_canopy_c", "cwsi"])

        elif self.fault == "ec_drift":
            # Probe bio-fouling / linear calibration drift while plant biology remains healthy!
            self._ec_drift_offset = min(2.2, self._ec_drift_offset + 0.14)
            ec = ec + self._ec_drift_offset
            override_channels.append("ec_ms_cm")

        elif self.fault == "ec_flatline":
            # Frozen ADC / severely bio-fouled sensor with zero variance while plant is healthy
            if self._flatline_ec_value is None:
                self._flatline_ec_value = round(ec + 1.15, 4)  # stuck high false reading
            ec = self._flatline_ec_value
            override_channels.append("ec_ms_cm")

        elif self.fault == "hypoxia":
            do = 3.35 + self._noise(0.12)
            vwc = 89.0 + self._noise(0.8) if self.cultivation_mode == "substrate_soil" else 100.0
            fv_fm = 0.645 + self._noise(0.008)
            temp_canopy = temp_air + 1.45 + self._noise(0.06)
            stem_strain = -7.5 + self._noise(0.4)
            override_channels.extend(["do_mg_l", "vwc_pct", "fv_fm", "temp_canopy_c", "cwsi", "stem_strain_um"])

        elif self.fault == "drought":
            vwc = 19.5 + self._noise(0.6)
            do = 7.3 + self._noise(0.08)
            fv_fm = 0.74 + self._noise(0.006)
            temp_canopy = temp_air + 1.55 + self._noise(0.07)
            stem_strain = -13.5 + self._noise(0.5)
            override_channels.extend(["vwc_pct", "fv_fm", "temp_canopy_c", "cwsi", "stem_strain_um"])

        elif self.fault == "salinity":
            # Genuine root-zone salinity distress (elevated EC + impaired physiology + turgor drop)
            ec = 3.28 + self._noise(0.04)
            fv_fm = 0.705 + self._noise(0.006)
            temp_canopy = temp_air + 1.05 + self._noise(0.05)
            stem_strain = -11.0 + self._noise(0.4)
            override_channels.extend(["ec_ms_cm", "fv_fm", "temp_canopy_c", "cwsi", "stem_strain_um"])

        # Clamp physical bounds and compute derived biophysical indices cleanly
        rh = max(5.0, min(99.5, rh))
        fv_fm = max(0.2, min(0.86, fv_fm))
        vpd_kpa = compute_vpd_kpa(temp_air, rh)
        leaf_vpd_kpa = compute_leaf_vpd_kpa(temp_canopy, temp_air, rh)
        dli_mol = compute_dli_mol(ppfd)
        et0 = penman_monteith_et0_mm_day(temp_air, rh, ppfd)
        cwsi = compute_cwsi(temp_canopy, temp_air, vpd_kpa, ppfd)

        packet: Dict[str, Any] = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "tick": self.tick,
            "cultivation_mode": self.cultivation_mode,
            "fault_active": self.fault,
            "vwc_pct": round(vwc, 2),
            "do_mg_l": round(do, 3),
            "ec_ms_cm": round(ec, 3),
            "ph": round(ph, 3),
            "no3_ppm": round(no3, 1),
            "ca_ppm": round(ca, 1),
            "temp_root_c": round(temp_root, 2),
            "ppfd_umol": round(ppfd, 1),
            "dli_mol": round(dli_mol, 2),
            "temp_air_c": round(temp_air, 2),
            "rh_pct": round(rh, 2),
            "vpd_kpa": vpd_kpa,
            "leaf_vpd_kpa": leaf_vpd_kpa,
            "et0_mm_day": et0,
            "co2_ppm": round(co2, 1),
            "temp_canopy_c": round(temp_canopy, 2),
            "cwsi": cwsi,
            "fv_fm": round(fv_fm, 4),
            "stem_strain_um": round(stem_strain, 2),
        }

        channel_sources: Dict[str, str] = {
            k: "SIM OVERRIDE" if k in override_channels else "BIOPHYSICAL SIM"
            for k in packet
            if k not in {"timestamp", "tick", "cultivation_mode", "fault_active"}
        }

        # Apply optional USB ESP32 overrides ONLY to channels NOT actively overridden by a demo fault
        hw_data = hardware.read_esp32() if apply_hardware else None
        if hw_data:
            for k, v in hw_data.items():
                if k not in override_channels:
                    packet[k] = round(float(v), 3)
                    channel_sources[k] = "USB ESP32"
            # Recompute dependent biophysical scalars if microclimate came from ESP32
            if ("temp_air_c" in hw_data or "rh_pct" in hw_data) and "vpd_kpa" not in override_channels:
                packet["vpd_kpa"] = compute_vpd_kpa(packet["temp_air_c"], packet["rh_pct"])
                packet["et0_mm_day"] = penman_monteith_et0_mm_day(
                    packet["temp_air_c"], packet["rh_pct"], packet["ppfd_umol"]
                )
            if "ppfd_umol" in hw_data and "dli_mol" not in override_channels:
                packet["dli_mol"] = compute_dli_mol(packet["ppfd_umol"])

        packet["provenance"] = {
            "telemetry_source": "USB ESP32 + SIM" if hw_data else ("SIM OVERRIDE" if self.fault else "BIOPHYSICAL SIM"),
            "hw_channels": [k for k, src in channel_sources.items() if src == "USB ESP32"],
            "override_channels": sorted(set(override_channels)),
            "channel_sources": channel_sources,
        }
        return packet


def compress_packet(packet: Dict[str, Any]) -> Dict[str, Any]:
    """Serialize and zlib-compress a Loop 2 summary snapshot (< 1 KB target)."""
    raw_bytes = json.dumps(packet, separators=(",", ":")).encode("utf-8")
    compressed = zlib.compress(raw_bytes, level=9)
    b64 = base64.b64encode(compressed).decode("ascii")
    raw_len = len(raw_bytes)
    comp_len = len(compressed)
    return {
        "payload_b64": b64,
        "raw_bytes": raw_len,
        "compressed_bytes": comp_len,
        "compression_ratio": round(1.0 - (comp_len / max(raw_len, 1)), 4),
    }


def decompress_packet(payload_b64: str) -> Dict[str, Any]:
    """Decode and decompress a base64 + zlib Loop 2 telemetry packet."""
    raw = zlib.decompress(base64.b64decode(payload_b64.encode("ascii")))
    return dict(json.loads(raw.decode("utf-8")))


_DEFAULT_SIM = BiophysicalTwinSimulator()


def get_simulator() -> BiophysicalTwinSimulator:
    return _DEFAULT_SIM


def set_fault(fault_name: Optional[str]) -> Optional[str]:
    return _DEFAULT_SIM.set_fault(fault_name)


def read_current() -> Dict[str, Any]:
    return _DEFAULT_SIM.read_current()
