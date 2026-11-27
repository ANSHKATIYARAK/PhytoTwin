"""Unit tests for the PhytoTwin OpenCV/NumPy vegetation & stress-zoning pipeline."""

from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np

from app.cv_pipeline import EdgeVisionPipeline, analyze_image, segment_vegetation


def _make_synthetic_rosette(
    inner_color_bgr=(30, 170, 30),
    outer_color_bgr=(30, 170, 30),
    radius: int = 120,
) -> np.ndarray:
    """Create a controlled geometric rosette for invariant geometry/zoning verification."""
    img = np.full((360, 480, 3), 25, dtype=np.uint8)
    cx, cy = 240, 180
    cv2.circle(img, (cx, cy), radius, outer_color_bgr, thickness=-1)
    cv2.circle(img, (cx, cy), int(0.35 * radius), inner_color_bgr, thickness=-1)
    return img


def test_exgr_segmentation_isolates_green_canopy() -> None:
    img = _make_synthetic_rosette()
    for method in ("exg", "exgr", "exgr_lab_fusion"):
        mask, exg, exgr = segment_vegetation(img, method=method)  # type: ignore[arg-type]
        assert mask.shape == img.shape[:2]
        fg_frac = np.count_nonzero(mask) / mask.size
        assert 0.15 < fg_frac < 0.45
        assert exg.dtype == np.float32
        assert exgr.dtype == np.float32


def test_radial_inner_vs_outer_stress_detection() -> None:
    # Inner tipburn/chlorosis (amber-brown inner center surrounded by healthy green outer leaf)
    inner_stressed = _make_synthetic_rosette(
        inner_color_bgr=(25, 165, 220),  # yellowish/amber inner zone
        outer_color_bgr=(35, 165, 35),   # healthy green outer canopy
    )
    metrics_ca, overlay, _ = analyze_image(inner_stressed, method="exgr_lab_fusion", render_overlay=True)
    assert overlay is not None
    assert metrics_ca["psa_cm2"] > 0.0
    assert metrics_ca["compactness"] > 0.70
    assert metrics_ca["inner_stress_idx"] > 0.35
    assert metrics_ca["inner_stress_idx"] > 1.5 * metrics_ca["outer_stress_idx"]

    # Uniformly healthy rosette should show near-zero stress in both zones
    healthy = _make_synthetic_rosette()
    metrics_ok, _, _ = analyze_image(healthy, method="exgr_lab_fusion", render_overlay=False)
    assert metrics_ok["inner_stress_idx"] < 0.05
    assert metrics_ok["outer_stress_idx"] < 0.05


def test_empty_black_frame_safe_handling() -> None:
    black = np.zeros((240, 320, 3), dtype=np.uint8)
    metrics, overlay, _ = analyze_image(black)
    assert metrics["psa_cm2"] == 0.0
    assert metrics["inner_stress_idx"] == 0.0
    assert overlay is not None


def test_pipeline_mode_and_fault_switching(tmp_path: Path) -> None:
    ds_root = tmp_path / "dataset"
    for scen, col in [("healthy", (35, 165, 35)), ("co2_calcium_lock", (25, 165, 220))]:
        scen_dir = ds_root / scen
        scen_dir.mkdir(parents=True)
        img = _make_synthetic_rosette(inner_color_bgr=col, outer_color_bgr=(35, 165, 35))
        cv2.imwrite(str(scen_dir / "frame_00.jpg"), img)

    pipe = EdgeVisionPipeline(dataset_root=ds_root)
    m1 = pipe.process_frame()
    assert m1["scenario"] == "healthy"
    assert pipe.get_frame_bytes("raw") is not None
    assert pipe.get_frame_bytes("overlay") is not None

    pipe.set_fault("co2_calcium_lock")
    m2 = pipe.process_frame()
    assert m2["scenario"] == "co2_calcium_lock"
    assert m2["inner_stress_idx"] > m1["inner_stress_idx"]
