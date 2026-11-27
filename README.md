# PhytoTwin — Delay-Tolerant Edge-to-Remote Plant Growth Digital Twin

[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](pyproject.toml)
[![FastAPI](https://img.shields.io/badge/FastAPI-Edge%20Gateway-009688.svg)](app/main.py)
[![Offline Capable](https://img.shields.io/badge/Stage%20Demo-100%25%20Offline-success.svg)](app/ui/index.html)

**PhytoTwin** is a full-stack, hardware-extensible **Edge-to-Remote Plant Growth Digital Twin** designed for controlled-environment agriculture (CEA), open-field substrate farming, and delay-tolerant bioregenerative chambers. Instead of single-variable threshold alarms that break under probe bio-fouling or network outages, PhytoTwin fuses **1 Hz Edge Computer Vision**, **FAO-56 Penman–Monteith biophysical coupling**, an **innovation-gated adaptive Kalman probe soft-sensor**, and **chronological SQLite store-and-forward synchronization (`< 210 B` wire packets)**.

---

## System Architecture

```text
[1. Perception Layer]       Top-down RGB / KOMATSUNA / 32d Time-Lapse / Webcam
                            + Optional USB ESP32 (DHT22, Capacitive VWC, LDR)
                            + Coupled Biophysical Simulator (EC, DO, pH, Fv/Fm, CWSI, Strain)
                                   │
[2. Loop 1 — Edge (1 Hz)]   ExGR + CIELAB Canopy Segmentation & 0.45*R_max Radial Zoning
  (100% Offline Safe)       + Adaptive Kalman Probe Soft-Sensor (EC/pH Drift & Flatline Gating)
                            + 6-Regime Cross-Stress Disambiguation & GDD/DLI Logistic Assimilator
                            + Local SQLite Persistence (`edge_store.db`) + Actuator Dispatch
                                   │
[3. Loop 2 — Remote Sync]   Compressed `< 1 KB` (`~200 B` zlib L9) JSON Snapshots (No Raw Images!)
  (Delay / Blackout Tolerant) Buffers to SQLite during blackouts -> FIFO Replay on Reconnect
                                   │
[4. Mission Control UI]     Zero-CDN 4-Panel Live WebSocket Dashboard (`http://127.0.0.1:8000`)
```

---

## Key Verified Empirical Results (`evaluation/results.json`)

All benchmarks were executed against downloaded open-access academic datasets (`datasets/MANIFEST.json`):

| Benchmark | Dataset / Scope | Key Verified Outcome |
| :--- | :--- | :--- |
| **Canopy Segmentation** | KOMATSUNA RGB-D (`n = 300` masks) | **0.8558 IoU**, **0.9212 Dice F1**, PSA **$R^2 = 0.9982$** at **1.25 ms/frame** |
| **32-Day Growth Fit** | Hydroponic Lettuce Time-Lapse (`ic/lettuce-dataset-1`) | PSA `1.10 -> 76.39 cm²`, Verhulst-Pearl logistic fit **$R^2 = 0.9385$** |
| **Foliar Stress ROC-AUC** | Lettuce-NPK (`FN` vs `-N`, `-K`) & PlantVillage Scorch | **0.9597 AUC** (`-N`), **1.0000 AUC** (`-K`), **0.9750 AUC** (Scorch) |
| **Kalman Soft-Sensor** | Zenodo `10.5281/zenodo.18023932` (`240` ticks w/ ramp & flatline) | Drift RMSE **`0.0681`** vs `1.3823 mS/cm` Raw (**-95.1%**), **0.00% FSAR**, **100% True Salinity Recall** |
| **Multi-Stress Ablation** | `600` balanced trials across 6 physiological & fault regimes | **100.0% Accuracy / 1.000 Macro-F1** vs `83.33%` single-sensor baseline |
| **Wageningen AGC 2022** | 6 greenhouse compartments (`75,551` 5-min rows + `PlantWeight.csv`) | `CVA` fresh biomass logistic fit **$R^2 = 0.9938$** |
| **Delay-Tolerant Sync** | `720` AGC-derived Loop-2 packets across 360-packet blackout | **`200.1 B` mean** (`204 B` max, **100% < 1 KB**), **0 packet loss** |

---

## Project Structure

- [`app/`](app/) — FastAPI server (`main.py`), physics equations (`physics.py`), biophysical simulator + ESP32 fusion (`telemetry.py`), OpenCV/NumPy vision & radial zoning (`cv_pipeline.py`), adaptive Kalman & cross-stress diagnostics (`diagnostics.py`), SQLite FIFO queue (`database.py`), serial hardware bridge (`hardware.py`), offline 4-panel dashboard (`ui/`).
- [`firmware/esp32_sensor_node/`](firmware/esp32_sensor_node/esp32_sensor_node.ino) — Ready-to-flash Arduino/ESP32 sketch streaming JSON telemetry over 115200 baud USB Serial and executing downstream actuator commands.
- [`datasets/`](datasets/README.md) — Verified academic datasets (Wageningen AGC 2022, KOMATSUNA RGB-D, 32-Day Hydroponic Lettuce, Lettuce-NPK, PlantVillage/PlantDoc, and 7 Zenodo CC-BY-4.0 datasets).
- [`papers/`](papers/README.md) — Literature corpus (`10` arXiv PDFs, `10` OpenAlex PDFs, `16` Europe PMC full-text papers) + [`Remote_Monitoring_of_Plant_Growth_Research.md`](Remote_Monitoring_of_Plant_Growth_Research.md).
- [`evaluation/`](evaluation/run_experiments.py) — Reproducible 5-experiment evaluation suite, Jupyter notebook (`evaluation.ipynb`), `results.json`, CSV tables (`tables/`), and 300 DPI publication figures (`figures/`).
- [`paper/`](paper/manuscript.md) — Full Q1 IMRaD research manuscript draft (`manuscript.md`) and BibTeX bibliography (`references.bib`).
- [`tests/`](tests/) — Deterministic unit & FastAPI/WebSocket integration test suite (`pytest`).

---

## Quickstart (Windows / Linux, 100% Offline Capable)

```powershell
# 1. Create virtual environment & install dependencies
uv venv .venv
uv pip install --python .venv\Scripts\python.exe -r requirements.txt -r requirements-dev.txt

# 2. (Optional) Re-download all public datasets & vendor Chart.js locally
.venv\Scripts\python.exe scripts\fetch_datasets.py

# 3. Run unit & integration test suite + linter
.venv\Scripts\python.exe -m pytest -v
.venv\Scripts\python.exe -m ruff check app tests scripts evaluation

# 4. Run full Q1 research evaluation & generate figures
$env:PYTHONPATH="."; .venv\Scripts\python.exe evaluation\run_experiments.py

# 5. Launch PhytoTwin Mission Control Server & Edge Loop (1 Hz)
.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```
Open **`http://127.0.0.1:8000`** in any browser to access the 4-panel Mission Control dashboard, toggle **Communication Blackout**, inject faults (**CO₂ Ca-Lock**, **EC Probe Drift**, **EC Flatline**, **Root Hypoxia**, **Substrate Drought**, **True Salinity**), switch between **Curated Stress Scenarios**, **32-Day Lettuce Time-Lapse**, **KOMATSUNA Ground-Truth Masks**, or **Webcam Live**, and inspect compressed `< 1 KB` wire packets.
