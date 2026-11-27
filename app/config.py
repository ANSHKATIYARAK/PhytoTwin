"""Centralized configuration for the PhytoTwin Edge-to-Remote Digital Twin."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field

CultivationMode = Literal["substrate_soil", "hydroponic_soilless"]
VisionMode = Literal["dataset", "timelapse_32d", "komatsuna_gt", "live"]


class Settings(BaseModel):
    """Runtime settings with environment-variable overrides (zero external config deps)."""

    SERIAL_PORT: str = Field(default_factory=lambda: os.getenv("PHYTOTWIN_SERIAL_PORT", "COM3"))
    SERIAL_BAUD: int = Field(default_factory=lambda: int(os.getenv("PHYTOTWIN_SERIAL_BAUD", "115200")))
    CULTIVATION_MODE: CultivationMode = Field(
        default_factory=lambda: os.getenv("PHYTOTWIN_CULTIVATION_MODE", "substrate_soil")  # type: ignore[arg-type]
    )
    VISION_MODE: VisionMode = Field(
        default_factory=lambda: os.getenv("PHYTOTWIN_VISION_MODE", "dataset")  # type: ignore[arg-type]
    )
    CAMERA_INDEX: int = Field(default_factory=lambda: int(os.getenv("PHYTOTWIN_CAMERA_INDEX", "0")))
    DB_PATH: Path = Field(
        default_factory=lambda: Path(
            os.getenv("PHYTOTWIN_DB_PATH", str(Path(__file__).resolve().parent / "edge_store.db"))
        )
    )
    LOG_LEVEL: str = Field(default_factory=lambda: os.getenv("PHYTOTWIN_LOG_LEVEL", "INFO"))

    # Tray-to-camera geometric calibration (cm^2 per pixel at canonical 480p normalized frame).
    # Evaluated against KOMATSUNA and 32-day overhead lettuce calibration geometry.
    PSA_CM2_PER_PX: float = Field(
        default_factory=lambda: float(os.getenv("PHYTOTWIN_PSA_CM2_PER_PX", "0.0022"))
    )

    EDGE_TICK_SECONDS: float = Field(
        default_factory=lambda: float(os.getenv("PHYTOTWIN_EDGE_TICK_SECONDS", "1.0"))
    )
    SYNC_CADENCE_TICKS: int = Field(
        default_factory=lambda: int(os.getenv("PHYTOTWIN_SYNC_CADENCE_TICKS", "2"))
    )

    # Agronomic phenology constants (Lactuca sativa / leafy greens default calibrated to AGC 2022)
    CROP_T_BASE_C: float = 4.0
    CROP_GDD_TARGET: float = 600.0
    CROP_DLI_TARGET: float = 550.0
    CROP_MAX_PSA_CM2: float = 340.0
    BIOMASS_G_PER_CM2_PSA: float = 0.72
