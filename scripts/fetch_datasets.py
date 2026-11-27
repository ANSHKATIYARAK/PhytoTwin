#!/usr/bin/env python3
"""Reproducible dataset downloader for PhytoTwin & Q1 research benchmarks.

Fetches open-access plant phenotyping, time-lapse growth, and greenhouse/soil/
hydroponic telemetry datasets from verified public academic repositories using
parallel atomic downloads with retry and integrity checks:
1. Koidra / Wageningen AGC 2022 Greenhouse Lettuce (MIT, HuggingFace koidra/GH_Lettuce)
2. KOMATSUNA RGB-D Plant Growth & Segmentation Masks (Kyushu Univ., ICCVW 2017)
3. Hydroponic Lettuce 32-Day Time-Lapse + Sensors (CC-BY-SA-4.0, GitHub ic/lettuce-dataset-1)
4. Hydroponic Lettuce NPK Deficiency Imagery (GitHub ethanclewis/Lettuce-NPK)
5. Curated PlantVillage & PlantDoc Foliar Stress Subset (GitHub spMohanty & pratikkayal)
6. Zenodo CC-BY-4.0 Multi-Modal Sensor Benchmarks (DOIs: 10.5281/zenodo.17794636,
   .18023932, .19386720, .20394352, .15185308, .18958752, .8410252)

Also vendors Chart.js v4.4.7 (UMD) locally into ``app/ui/vendor/`` for offline UI use.
"""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import time
import urllib.parse
import zipfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Tuple

import requests
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
DATASETS_DIR = ROOT / "datasets"
VENDOR_DIR = ROOT / "app" / "ui" / "vendor"
APP_DATASET_DIR = ROOT / "app" / "ui" / "dataset"

TIMEOUT = (15, 30)  # (connect, read per chunk)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_image(path: Path) -> bool:
    try:
        with Image.open(path) as img:
            img.verify()
        return True
    except Exception:
        return False


def download_file(url: str, dest: Path, expected_size: int | None = None, retries: int = 3) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 0:
        if expected_size and dest.stat().st_size != expected_size:
            pass
        elif dest.suffix.lower() in {".jpg", ".jpeg", ".png"} and not verify_image(dest):
            dest.unlink(missing_ok=True)
        else:
            return dest

    part = dest.with_suffix(dest.suffix + ".part")
    for attempt in range(1, retries + 1):
        try:
            with requests.get(url, stream=True, timeout=TIMEOUT) as r:
                r.raise_for_status()
                with part.open("wb") as f:
                    for chunk in r.iter_content(chunk_size=65536):
                        if chunk:
                            f.write(chunk)
            if part.stat().st_size == 0:
                raise IOError("Empty file received")
            shutil.move(str(part), str(dest))
            return dest
        except Exception as exc:
            part.unlink(missing_ok=True)
            if attempt == retries:
                raise RuntimeError(f"Failed downloading {url}: {exc}") from exc
            time.sleep(1.5 * attempt)
    return dest


def download_batch(
    jobs: List[Tuple[str, Path, int | None]],
    max_workers: int = 6,
    skip_failures: bool = False,
) -> int:
    if not jobs:
        return 0
    ok_count = 0
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        futs = {pool.submit(download_file, u, d, s): (u, d) for u, d, s in jobs}
        done = 0
        for fut in as_completed(futs):
            done += 1
            try:
                fut.result()
                ok_count += 1
            except Exception as exc:
                if not skip_failures:
                    raise
                print(f"  [warn] skipped broken remote asset: {exc}")
            if done % 20 == 0 or done == len(jobs):
                print(f"  batch progress: {done}/{len(jobs)}")
    return ok_count


def fetch_vendor_chartjs() -> Dict[str, Any]:
    url = "https://cdn.jsdelivr.net/npm/chart.js@4.4.7/dist/chart.umd.min.js"
    dest = VENDOR_DIR / "chart.umd.min.js"
    download_file(url, dest)
    return {
        "name": "Chart.js v4.4.7 UMD",
        "source": url,
        "local_path": str(dest.relative_to(ROOT)),
        "bytes": dest.stat().st_size,
        "sha256": sha256_file(dest),
    }


def fetch_agc2022_lettuce() -> Dict[str, Any]:
    print("[1/6] Fetching Wageningen AGC 2022 Lettuce dataset...")
    out_dir = DATASETS_DIR / "agc2022_lettuce"
    info = requests.get("https://huggingface.co/api/datasets/koidra/GH_Lettuce", timeout=30).json()
    targets = [
        s["rfilename"]
        for s in info.get("siblings", [])
        if s["rfilename"].startswith("GH_Lettuce/Koidra.AGC2022.1/")
    ]
    jobs = []
    for rel in targets:
        short_rel = rel.replace("GH_Lettuce/Koidra.AGC2022.1/", "")
        url = f"https://huggingface.co/datasets/koidra/GH_Lettuce/resolve/main/{urllib.parse.quote(rel)}"
        jobs.append((url, out_dir / short_rel, None))
    download_batch(jobs, max_workers=6)
    downloaded = [p for p in out_dir.rglob("*") if p.is_file()]
    return {
        "name": "Wageningen AGC 2022 Lettuce (Koidra)",
        "license": "MIT",
        "source": "https://huggingface.co/datasets/koidra/GH_Lettuce",
        "files_count": len(downloaded),
        "total_mb": round(sum(p.stat().st_size for p in downloaded) / 1e6, 2),
    }


def fetch_komatsuna_rgbd() -> Dict[str, Any]:
    print("[2/6] Fetching KOMATSUNA RGB-D dataset...")
    out_dir = DATASETS_DIR / "komatsuna_rgbd"
    base = "https://limu.ait.kyushu-u.ac.jp/~agri/komatsuna/"
    for name in ["rgbd_plant.zip", "rgbd_label.zip", "rgbd_readme.pdf"]:
        dest = out_dir / name
        download_file(base + name, dest)
        if name.endswith(".zip"):
            extract_dir = out_dir / name.replace(".zip", "")
            if not extract_dir.exists():
                extract_dir.mkdir(parents=True, exist_ok=True)
                with zipfile.ZipFile(dest, "r") as zf:
                    zf.extractall(extract_dir)
    plant_imgs = list((out_dir / "rgbd_plant").rglob("*.png"))
    label_imgs = list((out_dir / "rgbd_label").rglob("*.png"))
    return {
        "name": "KOMATSUNA RGB-D Plant Growth & Segmentation Dataset",
        "citation": "Uchiyama et al., IEEE ICCVW 2017",
        "source": base,
        "plant_frames": len(plant_imgs),
        "label_masks": len(label_imgs),
    }


def fetch_lettuce_timelapse_32d() -> Dict[str, Any]:
    print("[3/6] Fetching 32-Day Hydroponic Lettuce Time-Lapse...")
    out_dir = DATASETS_DIR / "lettuce_timelapse_32d"
    for fname in ["README.md", "LICENSE", "data/sensors.tsv"]:
        download_file(f"https://raw.githubusercontent.com/ic/lettuce-dataset-1/master/{fname}", out_dir / fname)

    items = requests.get("https://api.github.com/repos/ic/lettuce-dataset-1/contents/data", timeout=30).json()
    jpgs = sorted([x for x in items if x["name"].endswith(".jpg")], key=lambda x: x["name"])
    by_day: Dict[str, Dict[str, Any]] = {}
    for item in jpgs:
        day = item["name"].split("_")[0]
        if day not in by_day or "12.30" in item["name"] or "13.30" in item["name"]:
            if day in by_day and "12.30" in by_day[day]["name"]:
                continue
            by_day[day] = item

    frames_dir = out_dir / "daily_frames"
    jobs = [(it["download_url"], frames_dir / it["name"], it.get("size")) for _, it in sorted(by_day.items())]
    download_batch(jobs, max_workers=6)
    return {
        "name": "Hydroponic Lettuce 32-Day Growth Time-Lapse (ic/lettuce-dataset-1)",
        "license": "CC-BY-SA-4.0",
        "source": "https://github.com/ic/lettuce-dataset-1",
        "days_sampled": len(by_day),
    }


def fetch_lettuce_npk() -> Dict[str, Any]:
    print("[4/6] Fetching Hydroponic Lettuce NPK dataset (up to 15 per class)...")
    out_dir = DATASETS_DIR / "lettuce_npk"
    download_file("https://raw.githubusercontent.com/ethanclewis/Lettuce-NPK/main/README.md", out_dir / "README.md")
    counts = {}
    jobs = []
    for cls in ["FN", "-N", "-P", "-K"]:
        items = requests.get(
            f"https://api.github.com/repos/ethanclewis/Lettuce-NPK/contents/FNNPK/{cls}",
            timeout=30,
        ).json()
        imgs = sorted(
            [x for x in items if isinstance(x, dict) and x["name"].lower().endswith((".jpg", ".jpeg", ".png"))],
            key=lambda x: x["name"],
        )[:15]
        cls_dir = out_dir / cls.replace("-", "def_")
        for item in imgs:
            jobs.append((item["download_url"], cls_dir / item["name"], item.get("size")))
        counts[cls] = len(imgs)
    download_batch(jobs, max_workers=6)
    return {
        "name": "Hydroponic Lettuce NPK Nutrient Deficiency Dataset",
        "source": "https://github.com/ethanclewis/Lettuce-NPK",
        "classes": counts,
    }


def fetch_foliar_stress_rgb() -> Dict[str, Any]:
    print("[5/6] Fetching PlantVillage + PlantDoc curated foliar subset...")
    out_dir = DATASETS_DIR / "foliar_stress_rgb"
    jobs = []

    pv_classes = {
        "healthy_tomato": "Tomato___healthy",
        "scorch_strawberry": "Strawberry___Leaf_scorch",
        "yellow_curl_tomato": "Tomato___Tomato_Yellow_Leaf_Curl_Virus",
        "leaf_mold_tomato": "Tomato___Leaf_Mold",
        "early_blight_tomato": "Tomato___Early_blight",
    }
    for alias, gh_cls in pv_classes.items():
        url = f"https://api.github.com/repos/spMohanty/PlantVillage-Dataset/contents/raw/color/{urllib.parse.quote(gh_cls)}"
        items = requests.get(url, timeout=30).json()
        imgs = [x for x in items if isinstance(x, dict) and x["name"].lower().endswith((".jpg", ".jpeg", ".png"))][:20]
        for item in imgs:
            jobs.append((item["download_url"], out_dir / "plantvillage" / alias / item["name"], item.get("size")))

    pd_classes = {
        "healthy_tomato": "Tomato leaf",
        "yellow_virus_tomato": "Tomato leaf yellow virus",
        "mold_tomato": "Tomato mold leaf",
        "early_blight_tomato": "Tomato Early blight leaf",
    }
    for alias, gh_cls in pd_classes.items():
        url = f"https://api.github.com/repos/pratikkayal/PlantDoc-Dataset/contents/train/{urllib.parse.quote(gh_cls)}"
        items = requests.get(url, timeout=30).json()
        imgs = [x for x in items if isinstance(x, dict) and x["name"].lower().endswith((".jpg", ".jpeg", ".png"))][:12]
        for item in imgs:
            safe_name = re.sub(r'[<>:"/\\|?*]', "_", item["name"])
            jobs.append((item["download_url"], out_dir / "plantdoc" / alias / safe_name, item.get("size")))

    download_batch(jobs, max_workers=8, skip_failures=True)
    return {
        "name": "PlantVillage + PlantDoc Curated Foliar Stress Subset",
        "plantvillage_counts": {k: len(list((out_dir / "plantvillage" / k).glob("*.*"))) for k in pv_classes},
        "plantdoc_counts": {k: len(list((out_dir / "plantdoc" / k).glob("*.*"))) for k in pd_classes},
    }


def fetch_zenodo_benchmarks() -> List[Dict[str, Any]]:
    print("[6/6] Fetching Zenodo CC-BY-4.0 telemetry & plant stress datasets...")
    specs = [
        (17794636, ["Raw data Dosing Experiment.xlsx"], "zenodo_17794636_hydroponic_dosing"),
        (18023932, ["data_high_salt_basin.csv", "README.txt"], "zenodo_18023932_soil_ec_salt"),
        (20394352, ["green_light_lettuce_open_data (1).xlsx"], "zenodo_20394352_lettuce_spectra"),
        (18958752, ["Greenhouse_Climate_Window_data.xlsx"], "zenodo_18958752_greenhouse_window"),
        (15185308, ["FullData_MultidimesionalityOfDrought_05-11-2023.xlsx", "README.pdf"], "zenodo_15185308_drought"),
        (19386720, ["Supplementary data and code.zip"], "zenodo_19386720_plant_biomarker_salt"),
        (8410252, ["LettuceMassReference_2023_03_09.csv", "LettuceMassReference_2023_04_04.csv", "LettuceMassReference_2023_05_16.csv"], "zenodo_8410252_piikkio_mass"),
    ]
    out_meta = []
    jobs = []
    zip_extracts = []
    for rec_id, target_keys, folder in specs:
        rec = requests.get(f"https://zenodo.org/api/records/{rec_id}", timeout=30).json()
        meta = rec.get("metadata", {})
        rec_dir = DATASETS_DIR / folder
        rec_dir.mkdir(parents=True, exist_ok=True)
        files_map = {f["key"]: f for f in rec.get("files", [])}
        saved_meta = []
        for key in target_keys:
            if key not in files_map:
                continue
            finfo = files_map[key]
            dest = rec_dir / key
            jobs.append((finfo["links"]["self"], dest, finfo.get("size")))
            if key.endswith(".zip"):
                zip_extracts.append((dest, rec_dir / key.replace(".zip", "")))
            saved_meta.append({"file": key, "expected_bytes": finfo.get("size")})
        out_meta.append({
            "zenodo_id": rec_id,
            "doi": meta.get("doi"),
            "title": meta.get("title"),
            "license": meta.get("license", {}).get("id"),
            "folder": folder,
            "files": saved_meta,
        })

    download_batch(jobs, max_workers=6)
    for zpath, ext_dir in zip_extracts:
        if zpath.exists() and not ext_dir.exists():
            ext_dir.mkdir(parents=True, exist_ok=True)
            with zipfile.ZipFile(zpath, "r") as zf:
                zf.extractall(ext_dir)
    return out_meta


def populate_app_ui_dataset() -> Dict[str, int]:
    """Curate real plant frames into app/ui/dataset/<scenario>/ for the live Edge CV UI."""
    if APP_DATASET_DIR.exists():
        shutil.rmtree(APP_DATASET_DIR)

    counts: Dict[str, int] = {}

    def copy_frames(src_files: List[Path], target_dir: Path, limit: int) -> int:
        target_dir.mkdir(parents=True, exist_ok=True)
        n = 0
        for p in src_files:
            if n >= limit:
                break
            if not verify_image(p):
                continue
            # Store normalized <= 640px JPEG copies in app/ui/dataset so live CV is instant (<25ms)
            with Image.open(p) as im:
                rgb = im.convert("RGB")
                rgb.thumbnail((640, 480))
                out_file = target_dir / f"frame_{n:02d}.jpg"
                rgb.save(out_file, "JPEG", quality=90)
            n += 1
        return n

    kom_rgb = sorted((DATASETS_DIR / "komatsuna_rgbd" / "rgbd_plant").rglob("rgb_00_*.png"))
    if not kom_rgb:
        kom_rgb = sorted((DATASETS_DIR / "komatsuna_rgbd" / "rgbd_plant").rglob("*.png"))
    fn_imgs = sorted((DATASETS_DIR / "lettuce_npk" / "FN").glob("*.*"))
    k_imgs = sorted((DATASETS_DIR / "lettuce_npk" / "def_K").glob("*.*"))
    n_imgs = sorted((DATASETS_DIR / "lettuce_npk" / "def_N").glob("*.*"))
    scorch_imgs = sorted((DATASETS_DIR / "foliar_stress_rgb" / "plantvillage" / "scorch_strawberry").glob("*.*"))
    yellow_imgs = sorted((DATASETS_DIR / "foliar_stress_rgb" / "plantvillage" / "yellow_curl_tomato").glob("*.*"))
    mold_imgs = sorted((DATASETS_DIR / "foliar_stress_rgb" / "plantvillage" / "leaf_mold_tomato").glob("*.*"))
    blight_wild = sorted((DATASETS_DIR / "foliar_stress_rgb" / "plantdoc" / "early_blight_tomato").glob("*.*"))
    timelapse_imgs = sorted((DATASETS_DIR / "lettuce_timelapse_32d" / "daily_frames").glob("*.jpg"))

    counts["healthy"] = copy_frames(fn_imgs[:6] + kom_rgb[:6], APP_DATASET_DIR / "healthy", 12)
    counts["co2_calcium_lock"] = copy_frames(k_imgs[:6] + scorch_imgs[:6], APP_DATASET_DIR / "co2_calcium_lock", 12)
    counts["ec_drift"] = copy_frames(fn_imgs[:8], APP_DATASET_DIR / "ec_drift", 8)
    counts["hypoxia"] = copy_frames(n_imgs[:6] + mold_imgs[:4] + yellow_imgs[:2], APP_DATASET_DIR / "hypoxia", 12)
    counts["drought"] = copy_frames(yellow_imgs[:6] + blight_wild[:6], APP_DATASET_DIR / "drought", 12)
    counts["timelapse_32d"] = copy_frames(timelapse_imgs, APP_DATASET_DIR / "timelapse_32d", len(timelapse_imgs))

    # Preserve exact PNG masks for KOMATSUNA GT mode
    gt_dir = APP_DATASET_DIR / "komatsuna_gt"
    (gt_dir / "rgb").mkdir(parents=True, exist_ok=True)
    (gt_dir / "mask").mkdir(parents=True, exist_ok=True)
    label_root = DATASETS_DIR / "komatsuna_rgbd" / "rgbd_label"
    plant_root = DATASETS_DIR / "komatsuna_rgbd" / "rgbd_plant"
    matched = 0
    for rgb_p in sorted(plant_root.rglob("rgb_00_*.png"))[:15]:
        lbl_name = rgb_p.name.replace("rgb_", "label_")
        lbl_matches = list(label_root.rglob(lbl_name))
        if lbl_matches and verify_image(rgb_p) and verify_image(lbl_matches[0]):
            shutil.copy2(rgb_p, gt_dir / "rgb" / f"frame_{matched:02d}.png")
            shutil.copy2(lbl_matches[0], gt_dir / "mask" / f"frame_{matched:02d}.png")
            matched += 1
    counts["komatsuna_gt"] = matched
    return counts


def main() -> None:
    DATASETS_DIR.mkdir(parents=True, exist_ok=True)
    manifest: Dict[str, Any] = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "vendor": fetch_vendor_chartjs(),
        "datasets": {},
    }
    manifest["datasets"]["agc2022_lettuce"] = fetch_agc2022_lettuce()
    manifest["datasets"]["komatsuna_rgbd"] = fetch_komatsuna_rgbd()
    manifest["datasets"]["lettuce_timelapse_32d"] = fetch_lettuce_timelapse_32d()
    manifest["datasets"]["lettuce_npk"] = fetch_lettuce_npk()
    manifest["datasets"]["foliar_stress_rgb"] = fetch_foliar_stress_rgb()
    manifest["datasets"]["zenodo_benchmarks"] = fetch_zenodo_benchmarks()
    manifest["app_ui_dataset_counts"] = populate_app_ui_dataset()

    manifest_path = DATASETS_DIR / "MANIFEST.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"All datasets downloaded and indexed at {manifest_path}")
    print("App UI dataset counts:", manifest["app_ui_dataset_counts"])


if __name__ == "__main__":
    main()
