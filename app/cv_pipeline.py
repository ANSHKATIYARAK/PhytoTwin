"""Edge computer-vision phenotyping pipeline for PhytoTwin.

Implements normalized RGB vegetation segmentation (ExG, ExG-ExR, and ExGR+CIELAB
hole-filled fusion), canopy morphometrics (PSA, perimeter, compactness), deterministic
CIELAB/HSV chlorosis & necrosis quantification, and radial inner-young (d < 0.45 R_max)
vs. outer-mature canopy stress zoning with annotated visual overlays.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any, Dict, List, Literal, Optional, Tuple

import cv2
import numpy as np

from .config import Settings, VisionMode

SegMethod = Literal["exg", "exgr", "exgr_lab_fusion"]


def _normalize_frame(img_bgr: np.ndarray, max_dim: int = 480) -> np.ndarray:
    """Resize preserving aspect ratio so canonical geometry stays calibration-consistent."""
    if img_bgr is None or img_bgr.size == 0:
        return np.zeros((360, 480, 3), dtype=np.uint8)
    h, w = img_bgr.shape[:2]
    scale = max_dim / max(h, w)
    if abs(scale - 1.0) > 0.02:
        new_w = max(32, int(round(w * scale)))
        new_h = max(32, int(round(h * scale)))
        interp = cv2.INTER_AREA if scale < 1.0 else cv2.INTER_LINEAR
        return cv2.resize(img_bgr, (new_w, new_h), interpolation=interp)
    return img_bgr.copy()


def segment_vegetation(
    img_bgr: np.ndarray,
    method: SegMethod = "exgr_lab_fusion",
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Compute canopy binary mask (uint8 0/255), ExG index map, and ExGR index map."""
    bgr_f = img_bgr.astype(np.float32)
    b, g, r = bgr_f[:, :, 0], bgr_f[:, :, 1], bgr_f[:, :, 2]
    total = r + g + b + 1e-5
    rn, gn, bn = r / total, g / total, b / total

    exg = 2.0 * gn - rn - bn
    exr = 1.4 * rn - gn
    exgr = exg - exr

    hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)
    lab = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2LAB)
    h_ch, s_ch, v_ch = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
    a_lab, b_lab = lab[:, :, 1], lab[:, :, 2]

    if method == "exg":
        raw_mask = ((exg > 0.12) & (s_ch > 35)).astype(np.uint8) * 255
        k_size = 3
    elif method == "exgr":
        raw_mask = ((exgr > 0.05) & (s_ch > 35)).astype(np.uint8) * 255
        k_size = 3
    else:
        # ExGR + CIELAB fusion: green seed (calibrated ExG + negative a*) + contiguous bright chlorotic leaf
        green_seed = (
            ((exg > 0.115) & (exgr > 0.02) & (s_ch > 42) & (a_lab < 124))
            | ((exg > 0.145) & (s_ch > 45))
        )
        yellow_foliage = (
            (h_ch >= 18) & (h_ch <= 34) & (s_ch >= 85) & (v_ch >= 110) & (b_lab >= 160) & (a_lab <= 125)
        )
        combined = (green_seed | yellow_foliage).astype(np.uint8)
        num_labels, labels = cv2.connectedComponents(combined)
        raw_bool = np.zeros_like(green_seed, dtype=bool)
        if num_labels > 1:
            green_labels = np.unique(labels[green_seed])
            for lbl in green_labels:
                if lbl != 0:
                    raw_bool |= labels == lbl
        else:
            raw_bool = green_seed
        raw_mask = raw_bool.astype(np.uint8) * 255
        k_size = 3

    # Crisp morphological noise cleanup & hole-filling inside external leaf contours
    k_open = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k_size, k_size))
    k_close = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k_size, k_size))
    mask = cv2.morphologyEx(raw_mask, cv2.MORPH_OPEN, k_open)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, k_close)

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    min_area = 0.0008 * img_bgr.shape[0] * img_bgr.shape[1]
    clean_mask = np.zeros_like(mask)
    kept = [c for c in contours if cv2.contourArea(c) >= min_area]
    if kept:
        cv2.drawContours(clean_mask, kept, -1, 255, thickness=cv2.FILLED)

    return clean_mask, exg, exgr


def analyze_image(
    img_bgr: np.ndarray,
    method: SegMethod = "exgr_lab_fusion",
    psa_cm2_per_px: Optional[float] = None,
    render_overlay: bool = True,
) -> Tuple[Dict[str, Any], Optional[np.ndarray], np.ndarray]:
    """Run full phenotyping, radial stress zoning, and overlay rendering on an image.

    Returns ``(metrics_dict, overlay_bgr_or_None, normalized_raw_bgr)``.
    """
    norm_img = _normalize_frame(img_bgr, max_dim=480)
    cal = psa_cm2_per_px if psa_cm2_per_px is not None else Settings().PSA_CM2_PER_PX
    mask, exg, _ = segment_vegetation(norm_img, method=method)

    area_px = int(np.count_nonzero(mask))
    h, w = mask.shape

    if area_px < 25:
        metrics = {
            "psa_cm2": 0.0,
            "area_px": 0,
            "perimeter_cm": 0.0,
            "compactness": 0.0,
            "inner_stress_idx": 0.0,
            "outer_stress_idx": 0.0,
            "inner_outer_ratio": 1.0,
            "leaf_chlorosis_pct": 0.0,
            "leaf_necrosis_pct": 0.0,
            "centroid_xy": [round(w / 2.0, 1), round(h / 2.0, 1)],
            "r_max_px": 0.0,
            "image_shape": [h, w],
        }
        overlay = norm_img.copy() if render_overlay else None
        return metrics, overlay, norm_img

    # Morphometrics from external contours
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    total_perim_px = float(sum(cv2.arcLength(c, True) for c in contours))
    px_scale_cm = math.sqrt(cal)
    psa_cm2 = round(area_px * cal, 2)
    perimeter_cm = round(total_perim_px * px_scale_cm, 2)
    compactness = round(
        min(1.0, (4.0 * math.pi * area_px) / max(total_perim_px**2, 1e-6)),
        4,
    )

    # Radial inner-young vs. outer-mature partitioning (0.45 * R_max)
    m = cv2.moments(mask)
    cx = float(m["m10"] / max(m["m00"], 1.0))
    cy = float(m["m01"] / max(m["m00"], 1.0))

    ys, xs = np.nonzero(mask)
    dists = np.sqrt((xs.astype(np.float32) - cx) ** 2 + (ys.astype(np.float32) - cy) ** 2)
    r_max = float(np.percentile(dists, 95)) if dists.size > 0 else 1.0
    r_inner_thresh = 0.45 * max(r_max, 1.0)

    yy, xx = np.ogrid[:h, :w]
    dist_map = np.sqrt((xx.astype(np.float32) - cx) ** 2 + (yy.astype(np.float32) - cy) ** 2)
    mask_bool = mask > 0
    inner_zone = mask_bool & (dist_map < r_inner_thresh)
    outer_zone = mask_bool & (dist_map >= r_inner_thresh)

    # CIELAB + HSV chlorosis and necrosis stress detection inside canopy mask
    hsv = cv2.cvtColor(norm_img, cv2.COLOR_BGR2HSV)
    lab = cv2.cvtColor(norm_img, cv2.COLOR_BGR2LAB)
    h_ch, s_ch, v_ch = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
    l_lab, a_lab, b_lab = lab[:, :, 0], lab[:, :, 1], lab[:, :, 2]

    necrotic = mask_bool & (
        ((h_ch <= 21) & (s_ch >= 30))
        | ((h_ch >= 164) & (s_ch >= 30))
        | ((a_lab >= 126) & (l_lab < 165))
        | ((exg <= 0.02) & (v_ch < 135))
    )
    chlorotic = (
        mask_bool
        & (~necrotic)
        & (
            ((h_ch >= 18) & (h_ch <= 32) & (s_ch >= 55) & (exg <= 0.11))
            | ((a_lab >= 121) & (b_lab >= 152) & (exg <= 0.11))
            | ((b_lab >= 175) & (h_ch <= 34) & (l_lab >= 155))
        )
    )
    stressed = necrotic | chlorotic

    inner_count = max(int(np.count_nonzero(inner_zone)), 1)
    outer_count = max(int(np.count_nonzero(outer_zone)), 1)
    inner_stress = float(np.count_nonzero(stressed & inner_zone)) / inner_count
    outer_stress = float(np.count_nonzero(stressed & outer_zone)) / outer_count

    chlorosis_pct = round(100.0 * float(np.count_nonzero(chlorotic)) / area_px, 2)
    necrosis_pct = round(100.0 * float(np.count_nonzero(necrotic)) / area_px, 2)

    overlay = None
    if render_overlay:
        overlay = (norm_img.astype(np.float32) * 0.35).astype(np.uint8)
        overlay[mask_bool] = norm_img[mask_bool]
        # Highlight chlorotic pixels in amber and necrotic pixels in crimson
        if np.any(chlorotic):
            overlay[chlorotic] = np.clip(
                0.35 * norm_img[chlorotic] + 0.65 * np.array([0, 185, 255]), 0, 255
            ).astype(np.uint8)
        if np.any(necrotic):
            overlay[necrotic] = np.clip(
                0.30 * norm_img[necrotic] + 0.70 * np.array([48, 48, 240]), 0, 255
            ).astype(np.uint8)
        cv2.drawContours(overlay, contours, -1, (74, 222, 128), 2)
        cv2.circle(overlay, (int(round(cx)), int(round(cy))), int(round(r_inner_thresh)), (255, 230, 80), 2)
        cv2.drawMarker(overlay, (int(round(cx)), int(round(cy))), (255, 255, 255), cv2.MARKER_CROSS, 12, 1)

    metrics = {
        "psa_cm2": psa_cm2,
        "area_px": area_px,
        "perimeter_cm": perimeter_cm,
        "compactness": compactness,
        "inner_stress_idx": round(inner_stress, 4),
        "outer_stress_idx": round(outer_stress, 4),
        "inner_outer_ratio": round(inner_stress / max(outer_stress, 1e-3), 3),
        "leaf_chlorosis_pct": chlorosis_pct,
        "leaf_necrosis_pct": necrosis_pct,
        "centroid_xy": [round(cx, 1), round(cy, 1)],
        "r_max_px": round(r_max, 1),
        "image_shape": [h, w],
    }
    return metrics, overlay, norm_img


class EdgeVisionPipeline:
    """Stateful CV processor tracking time-lapse index, webcam fallback, and last frames."""

    def __init__(self, dataset_root: Optional[Path] = None) -> None:
        settings = Settings()
        self.dataset_root = dataset_root or (Path(__file__).resolve().parent / "ui" / "dataset")
        self.mode: VisionMode = settings.VISION_MODE
        self.scenario: str = "healthy"
        self.frame_idx: int = 0
        self.prev_psa: Optional[float] = None
        self.smoothed_growth_rate: float = 8.5  # baseline cm^2/day for healthy mid-cycle rosette
        self._last_raw_jpg: Optional[bytes] = None
        self._last_overlay_jpg: Optional[bytes] = None
        self._last_gt_iou: Optional[float] = None

    def set_mode(self, mode: VisionMode) -> VisionMode:
        if mode in ("dataset", "timelapse_32d", "komatsuna_gt", "live"):
            self.mode = mode
            self.frame_idx = 0
        return self.mode

    def set_fault(self, fault_name: Optional[str]) -> str:
        """Select visual fault scenario while preserving explicit provenance."""
        mapping = {
            None: "healthy",
            "": "healthy",
            "reset": "healthy",
            "healthy": "healthy",
            "nominal": "healthy",
            "co2_calcium_lock": "co2_calcium_lock",
            "ec_drift": "ec_drift",
            "ec_flatline": "ec_drift",
            "hypoxia": "hypoxia",
            "drought": "drought",
            "salinity": "hypoxia",
        }
        self.scenario = mapping.get(fault_name, "healthy")
        self.frame_idx = 0
        return self.scenario

    def _folder_for_current_state(self) -> Path:
        if self.mode == "timelapse_32d":
            return self.dataset_root / "timelapse_32d"
        if self.mode == "komatsuna_gt":
            return self.dataset_root / "komatsuna_gt" / "rgb"
        return self.dataset_root / self.scenario

    def _load_dataset_frame(self) -> Tuple[np.ndarray, Optional[np.ndarray], str]:
        folder = self._folder_for_current_state()
        files: List[Path] = []
        if folder.is_dir():
            files = sorted(
                p for p in folder.iterdir() if p.suffix.lower() in {".jpg", ".jpeg", ".png"}
            )
        if not files:
            return np.zeros((360, 480, 3), dtype=np.uint8), None, "NO_DATASET_FRAME"

        idx = self.frame_idx % len(files)
        self.frame_idx += 1
        path = files[idx]
        img = cv2.imread(str(path))
        gt_mask = None
        if self.mode == "komatsuna_gt":
            gt_path = self.dataset_root / "komatsuna_gt" / "mask" / path.name
            if gt_path.exists():
                gt_img = cv2.imread(str(gt_path), cv2.IMREAD_GRAYSCALE)
                if gt_img is not None:
                    norm = _normalize_frame(img, max_dim=480)
                    gt_resized = cv2.resize(
                        gt_img, (norm.shape[1], norm.shape[0]), interpolation=cv2.INTER_NEAREST
                    )
                    gt_mask = (gt_resized > 0).astype(np.uint8) * 255
        return img, gt_mask, f"{path.parent.name}/{path.name}"

    def _capture_live_frame(self) -> Tuple[Optional[np.ndarray], str]:
        cap = cv2.VideoCapture(Settings().CAMERA_INDEX)
        ret, frame = cap.read()
        cap.release()
        if ret and frame is not None:
            return frame, "WEBCAM_0"
        return None, "WEBCAM_UNAVAILABLE"

    def process_frame(self, time_step_days: float = 1.0 / 86400.0) -> Dict[str, Any]:
        """Acquire a frame cleanly, execute ExGR+CIELAB phenotyping, and encode UI previews."""
        gt_mask: Optional[np.ndarray] = None
        provenance = "CV DATASET"
        frame_label = ""

        if self.mode == "live":
            live_img, frame_label = self._capture_live_frame()
            if live_img is not None:
                frame = live_img
                provenance = "CV LIVE"
            else:
                frame, gt_mask, frame_label = self._load_dataset_frame()
                provenance = "CV DATASET FALLBACK"
        else:
            frame, gt_mask, frame_label = self._load_dataset_frame()
            provenance = "CV TIMELAPSE" if self.mode == "timelapse_32d" else ("CV KOMATSUNA GT" if self.mode == "komatsuna_gt" else "CV DATASET")

        metrics, overlay, norm_raw = analyze_image(frame, method="exgr_lab_fusion", render_overlay=True)

        # Evaluate IoU on-the-fly if viewing KOMATSUNA ground-truth mode
        gt_iou: Optional[float] = None
        if gt_mask is not None:
            pred_mask, _, _ = segment_vegetation(norm_raw, method="exgr_lab_fusion")
            inter = np.count_nonzero((pred_mask > 0) & (gt_mask > 0))
            union = np.count_nonzero((pred_mask > 0) | (gt_mask > 0))
            gt_iou = round(inter / max(union, 1), 4)
        self._last_gt_iou = gt_iou

        # Deterministic growth rate update without synthetic random noise
        psa = metrics["psa_cm2"]
        if self.prev_psa is not None and time_step_days > 1e-4:
            inst_rate = (psa - self.prev_psa) / time_step_days
            # Blend smoothed instantaneous derivative when scrubbing across multi-hour/day intervals
            self.smoothed_growth_rate = max(
                0.0, 0.7 * self.smoothed_growth_rate + 0.3 * max(0.0, inst_rate)
            )
        else:
            # In single-scenario gallery cycling, base growth rate scales with inverse stress
            stress_penalty = min(0.85, (metrics["leaf_chlorosis_pct"] + metrics["leaf_necrosis_pct"]) / 45.0)
            self.smoothed_growth_rate = round(11.5 * (1.0 - stress_penalty), 2)
        self.prev_psa = psa

        ok_r, buf_r = cv2.imencode(".jpg", norm_raw, [int(cv2.IMWRITE_JPEG_QUALITY), 85])
        if ok_r:
            self._last_raw_jpg = buf_r.tobytes()
        if overlay is not None:
            ok_o, buf_o = cv2.imencode(".jpg", overlay, [int(cv2.IMWRITE_JPEG_QUALITY), 85])
            if ok_o:
                self._last_overlay_jpg = buf_o.tobytes()

        metrics["growth_rate_cm2_day"] = round(self.smoothed_growth_rate, 2)
        metrics["provenance"] = provenance
        metrics["vision_mode"] = self.mode
        metrics["scenario"] = self.scenario
        metrics["frame_label"] = frame_label
        metrics["gt_iou"] = gt_iou
        return metrics

    def get_frame_bytes(self, kind: Literal["raw", "overlay"]) -> Optional[bytes]:
        return self._last_overlay_jpg if kind == "overlay" else self._last_raw_jpg


_DEFAULT_CV = EdgeVisionPipeline()


def get_pipeline() -> EdgeVisionPipeline:
    return _DEFAULT_CV


def set_fault(fault_name: Optional[str]) -> str:
    return _DEFAULT_CV.set_fault(fault_name)


def process_frame(time_step_days: float = 1.0 / 86400.0) -> Dict[str, Any]:
    return _DEFAULT_CV.process_frame(time_step_days=time_step_days)
