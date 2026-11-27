# Design Document: PhytoTwin — Delay-Tolerant Edge-to-Remote Plant Growth Digital Twin

**Date:** 2026-11-27  
**Target Event:** Soil-Thon 2026 (Dec 3, 2026 — Theme: *Remote Monitoring of Plant Growth: Sensor-based and advanced technologies for monitoring plant growth*; Central Theme: *Can You Grow Your Food on Mars or the Moon?*)  
**Team & Demo Constraints:** 3-person team, 5-minute live presentation at PRP516, VIT Vellore; 6 days to build; zero internet dependency on stage.

---

## 1. Intent & Why

Standard smart-agriculture IoT projects stop at threshold alarms (`if moisture < 30% -> pump ON`) and assume constant, high-bandwidth cloud connectivity. That fails in two ways central to **Remote Monitoring of Plant Growth**:
1. **Single-sensor blindness:** Bulk soil/solution EC cannot distinguish individual nutrient imbalances, and leaf yellowing only appears *after* yield loss has begun. Different stresses (e.g., high-$\text{CO}_2$/low-VPD calcium lock vs. root hypoxia vs. salinity stress vs. submerged probe bio-fouling) mimic each other unless plant physiological signals, root-zone chemistry, microclimate, and computer vision are fused.
2. **Connectivity blackouts & bandwidth limits:** In sealed lunar/Martian chambers (with multi-minute signal delays and link blackouts) as well as remote Earth polyhouses/vertical farms, raw camera frames cannot stream continuously to a remote operator, and local monitoring/diagnostics must execute autonomously without cloud dependency.

**PhytoTwin** solves both with a **non-invasive, two-loop Edge-to-Remote Plant Growth Digital Twin**: an on-site Edge Gateway fuses root-zone probes, microclimate sensors, physiological plant biosensors, and top-down PlantCV-style computer vision at 1 Hz offline, diagnoses root causes and probe drift locally, and queues compressed (`< 1 KB`) JSON state packets for asynchronous sync to a Remote Mission Control dashboard whenever the communication link is open.

---

## 2. Goals, Non-Goals, and Anti-Goals

### Goals
- **Complete, topic-aligned implementation in < 6 days:** Deliver a self-contained, crash-proof live demo running locally on a single laptop (with optional ESP32 USB-serial hardware hookup) for a crisp 5-minute pitch.
- **Two-Loop Delay-Tolerant Pipeline:**
  - *Fast Local Loop (1 Hz):* Runs 100% offline inside the Edge Gateway—filtering telemetry, running CV leaf segmentation and stress zoning, executing cross-stress diagnostics and Kalman probe-drift substitution, and persisting state locally to SQLite.
  - *Slow Remote-Sync Loop:* Distills heavy camera imagery and high-rate streams into compressed `< 1 KB` JSON state snapshots (`gzip`/compact schema) buffered in SQLite during communication blackouts and flushed in-order upon link restoration.
- **Real Computer-Vision Growth Phenotyping:** Implement genuine OpenCV/NumPy Excess Green (`ExG = 2G - R - B` and `ExG - ExR`) background segmentation, Projected Shoot Area (`PSA` in $\text{cm}^2$), perimeter, compactness, growth velocity ($\Delta\text{PSA}/\Delta t$), and **radial inner-young vs. outer-mature leaf CIELAB/HSV stress detection** on live webcam feeds or bundled real plant time-lapse/stress image sequences.
- **Three Genuine Diagnostic Algorithms:**
  1. *Cross-Stress Disambiguation* (High-$\text{CO}_2$ Calcium-Lock Tipburn vs. Root Hypoxia vs. Osmotic/Salinity Distress vs. Healthy).
  2. *Submerged Probe Bio-Fouling & Drift Detector* using cross-modal physiological sanity checks + 1D Kalman soft-sensor substitution.
  3. *Phenological & Harvest-Window Assimilator* combining Growing Degree Days (GDD), Daily Light Integral (DLI), and observed CV Projected Shoot Area via scalar Kalman state assimilation.
- **4-Panel Mission Control & Edge Twin UI + Interactive Fault Controls:** Show real-time visualization and live reactions to fault injections during the 5-minute judge demo.

### Non-Goals
- Do **not** deploy separate heavy middleware stacks (no multi-container Grafana + InfluxDB + ThingsBoard + FIWARE Orion setup) for the hackathon prototype; one unified FastAPI + WebSocket + single-page web UI fulfills all four panels reliably on one laptop.
- Do **not** require physical \$1,000+ lab instrumentation (PAM chlorophyll fluorometer, $\text{NO}_3^-$/$\text{Ca}^{2+}$ ion-selective electrodes, optical DO, thermal IR array, RGB-D depth camera, or EIS analyzer) or train custom INT8 Vision Transformers from scratch within 6 days.
- Do **not** hardcode Mars-only logic into the core pipeline; keep the monitoring and diagnostic engine **planet-agnostic and independent** (applicable to sealed vertical farms, remote greenhouses, and lunar/Martian chambers alike), while allowing an optional "Link Blackout / Delay" simulation mode.

### Anti-Goals (What Would Make This Fail Even If It Runs)
- **Never fake simulated sensors as real hardware:** Every metric in the UI must visibly badge its source (`LIVE WEBCAM / CV`, `USB ESP32`, or `BIOPHYSICAL TWIN SIM`) so Biotech/Agri judges see complete scientific transparency.
- **Never depend on campus Wi-Fi or external cloud APIs** during the PRP516 stage demo.
- **Never ship naive single-variable rules** (`if EC > X`) that fail to disambiguate probe drift from genuine plant distress.

---

## 3. Constraints

- **Timeline:** Nov 27 → Dec 3, 2026 (6 days total, including rehearsal and slides).
- **Presentation Format:** 5 minutes total live pitch + live interactive demo at PRP516, VIT Vellore (cross-school judges spanning CS/IoT and Biotech/Agriculture).
- **Hardware Optionality:** Must run 100% deterministically on a Windows laptop with Python 3.11+ and a browser (using bundled real plant growth/stress frames and/or laptop webcam), with an optional plug-and-play USB-serial bridge (`pyserial`) if an ESP32 with basic probes (e.g., DHT22, LDR, capacitive moisture) is connected.

---

## 4. Approaches Considered & Selected

1. **Approach A — Full Industrial Stack + Multi-Hardware Rig (Rejected):**
   - Separate Dockerized ThingsBoard + FIWARE NGSI-LD + InfluxDB + Grafana + 11 physical probes + RGB-D camera + custom INT8 MobilePlantViT training.
   - *Trade-off:* High multi-service glue overhead and probe-calibration failure risk within a 6-day student timeline.
2. **Approach B — Basic ESP32 + Cloud Dashboard (Rejected):**
   - Microcontroller streaming T/RH/moisture to ThingSpeak/Blynk.
   - *Trade-off:* Too common; lacks computer-vision phenotyping, cross-stress diagnostics, and offline blackout resilience.
3. **Approach C — Unified Edge-to-Remote Digital Twin App + Real CV + Diagnostic/Kalman Engine + Optional USB ESP32 Bridge *(Selected)*:**
   - Single self-contained Python `FastAPI` + `WebSocket` + `SQLite` backend running the 1 Hz Edge Gateway, OpenCV/NumPy PlantCV phenotyping pipeline, biophysical simulator / optional `pyserial` ESP32 adapter, diagnostic intelligence engine, and compressed packet sync queue—serving a clean 4-panel web Mission Control UI on `http://localhost:8000`.
   - *Trade-off:* High-cost lab probes ($F_v/F_m$, DO, $\text{NO}_3^-$/$\text{Ca}^{2+}$ ISE, CWSI) are faithfully driven by a coupled biophysical simulator rather than physical lab meters unless real hardware is attached, in exchange for 100% crash-proof stage execution and deep multi-modal diagnostic proof.

---

## 5. System Architecture & Component Specifications

### 5.1 Two-Loop Data Flow & Dual-Clock Model
1. **Loop 1 — Fast Local Edge Loop (`1 Hz`, offline-capable):**
   - Reads current plant frame (from bundled real time-lapse/stress dataset folder or live webcam) and multi-modal telemetry frame (from coupled biophysical simulator + optional `ESP32` serial overrides).
   - **Provenance & Fault-Override State Machine (Engineering Call):** Every metric carries an explicit provenance tag (`CV LIVE`, `USB ESP32`, `BIOPHYSICAL SIM`, or `SIM OVERRIDE`). When a presenter triggers a fault button (`Inject High-CO2 Calcium Lock`, `Inject Root Hypoxia`, or `Inject EC Probe Bio-Fouling Drift`) while in `Webcam Live` or `ESP32 Serial` mode, the Edge engine automatically engages `SIM OVERRIDE` on the targeted fault channels and swaps the CV feed to the matching scenario frames (reversible via `Reset Healthy`), guaranteeing deterministic stage diagnostics without ever mislabeling simulated fault data as live hardware.
   - Runs **CV Phenotyping** (`ExG`, `ExG - ExR`, PSA, perimeter, compactness, radial inner vs. outer CIELAB/HSV stress ratios).
   - Runs **Diagnostic Intelligence Engine** (Cross-Stress Classifier, Probe-Drift Sanity Checker + Kalman Soft-Sensor, GDD/DLI/PSA Harvest Assimilator).
   - Appends every tick to local SQLite (`edge_store.db`) and maintains an outbound `sync_queue` table.
2. **Dual-Clock Phenology & Time-Lapse (Engineering Call):**
   - While telemetry, 10-tick probe-drift detection, and blackout packet sync run at **1 Hz wall-clock speed**, biological growth spans weeks. On startup, `edge_store.db` is pre-seeded with a **14-day daily growth history** (`day_1..day_14` GDD, DLI, PSA) so Panel 1 plots a realistic growth curve immediately. Live stress changes ($F_v/F_m$, CWSI, VPD lock) modulate an instantaneous growth-rate multiplier in the Harvest-Window Assimilator so `Days to Harvest` and `Projected Biomass` react within seconds during a 5-minute demo; an optional **Time-Lapse Scrubber (`1x` live vs. `6h/tick` accelerated playback)** lets judges watch multi-day canopy expansion on demand.
3. **Loop 2 — Slow Remote-Sync Loop (configurable `2s–5s` demo cadence, delay/blackout-tolerant):**
   - Builds a compact JSON telemetry summary packet containing averaged telemetry, phenotypic scalars (PSA, growth rate, inner/outer stress ratios—**never raw camera images**), active diagnosis, probe trust scores, and harvest ETA.
   - Serializes and `zlib`-compresses the payload, recording exact wire payload size in bytes (`< 1 KB`, displayed live in the UI).
   - If `link_online == True`, marks packet `SYNCED` and updates the Remote Mission Control Twin panels; if `link_online == False` (Blackout mode), stores packets in SQLite with status `QUEUED` while local Edge diagnostics and alerts continue uninterrupted, then replays and drains the queue chronologically upon reconnection.

### 5.2 Multi-Modal Telemetry Schema (Dual Cultivation Mode: Substrate/Soil & Soilless)
To align natively with **Soil-Thon** (soil/substrate) as well as soilless chambers and optional ESP32 capacitive soil probes, the schema supports selectable `cultivation_mode` (`substrate_soil` default, or `hydroponic_soilless`):
- **Root-Zone Loop:** `vwc_pct` (Volumetric Water Content via capacitive/FDR probe, optimal substrate window $35\%\text{–}65\%$; `> 80%` triggers waterlogging/hypoxia risk), `do_mg_l` (dissolved/pore $\text{O}_2$, baseline $> 6.0\text{ mg/L}$), `ec_ms_cm` (bulk pore/solution EC, baseline $1.8\text{–}2.2\text{ mS/cm}$), `ph` (baseline $5.5\text{–}6.5$), `no3_ppm`, `ca_ppm`.
- **Chamber Microclimate:** `ppfd_umol` ($\mu\text{mol}\cdot\text{m}^{-2}\cdot\text{s}^{-1}$), `dli_mol` ($\text{mol}\cdot\text{m}^{-2}\cdot\text{d}^{-1}$), `temp_air_c`, `rh_pct`, `vpd_kpa` (computed via Tetens saturation vapor pressure formula from `temp_air_c` and `rh_pct`), `co2_ppm`.
- **Plant-as-Sensor Bio-Signals:** `temp_canopy_c`, `cwsi` ($\in [0, 1]$, normalized $(T_{\text{canopy}} - T_{\text{air}})$ against wet/dry baselines), `fv_fm` (PSII chlorophyll fluorescence efficiency, healthy baseline $\approx 0.78\text{–}0.83$), `stem_strain_um` (turgor micro-strain variation).
- **CV Phenotypes (computed live from image):** `psa_cm2`, `growth_rate_cm2_day`, `perimeter_cm`, `compactness`, `inner_stress_idx`, `outer_stress_idx`, `leaf_chlorosis_pct`, `leaf_necrosis_pct`.

### 5.3 Edge Computer-Vision Pipeline (OpenCV + NumPy)
1. **Input Modes:**
   - *Bundled Time-Lapse / Stress Image Modes:* Real plant rosette/leaf frames organized by scenario (`healthy_growth`, `tipburn_ca_lock`, `hypoxia_wilt`, `salinity_stress`), plus live webcam mode (`cv2.VideoCapture(0)`).
2. **Vegetation Segmentation:**
   - Normalize RGB channels $r = R/(R+G+B+\epsilon)$, $g = G/(R+G+B+\epsilon)$, $b = B/(R+G+B+\epsilon)$ (or scaled $0\text{–}255$ `ExG = 2G - R - B`, `ExR = 1.4R - G`, `ExG - ExR`).
   - Apply threshold + morphological open/close to generate clean binary canopy mask, returning side-by-side raw frame and masked/annotated false-color stress overlay.
3. **Morphometrics:**
   - Compute `PSA` ($\text{cm}^2$ using tray reference calibration constant), contour perimeter, and compactness ($4\pi A / P^2$).
4. **Inner-Young vs. Outer-Mature Leaf Zoning:**
   - Compute mask centroid $(c_x, c_y)$ and effective canopy radius $R_{\max}$ (95th percentile distance of mask pixels from centroid).
   - Partition canopy pixels into **Inner Zone** ($d < 0.45\,R_{\max}$) and **Outer Zone** ($d \ge 0.45\,R_{\max}$).
   - Convert masked pixels to **CIELAB** and **HSV**; flag pixels with elevated `a*` / `b*` / low `G` or brownish hue/low value as chlorotic or necrotic, yielding `inner_stress_idx` and `outer_stress_idx`.

### 5.4 Diagnostic Intelligence Engine
1. **Cross-Stress Disambiguation Logic:**
   Evaluates explicit physiological signatures rather than isolated single-sensor thresholds:
   - **High-$\text{CO}_2$ Calcium-Lock (Tipburn):** `co2_ppm > 1200` AND `vpd_kpa < 0.45` AND `ec_ms_cm` within nominal $[1.6, 2.4]$ AND `cwsi > 0.28` AND `inner_stress_idx > 1.5 * outer_stress_idx` (and `inner_stress_idx > 0.12`). Diagnosis explains xylem-immobile $\text{Ca}^{2+}$ starvation in low-transpiring young inner leaves despite normal tank EC; recommends raising VPD/airflow rather than blindly dosing nutrients.
   - **Root Hypoxia / Waterlogging:** (`do_mg_l < 5.0` OR `vwc_pct > 80%`) AND `fv_fm < 0.72` AND `cwsi > 0.45` with canopy-wide (uniform) stress (`outer_stress_idx` and `inner_stress_idx` both elevated or rapid $F_v/F_m$ collapse despite adequate/excess water). Recommends stopping irrigation and increasing aeration/drainage.
   - **Substrate Drought Stress:** `vwc_pct < 25%` AND `cwsi > 0.45` AND `stem_strain_um` negative shrinkage while `do_mg_l` remains nominal. Recommends targeted irrigation pulse.
   - **Osmotic / Salinity Distress:** `ec_ms_cm > 2.8` (validated by physiological correlation—NOT flagged if EC probe is diagnosed as drifting!) AND `stem_strain_um` negative shrinkage AND `cwsi > 0.38` + `fv_fm` decline. Recommends leaching/reservoir dilution.
   - **Optimal / Nominal:** All parameters balanced.
2. **Submerged Probe Drift & Bio-Fouling Detector + Kalman Soft-Sensor:**
   - Runs a cross-modal consistency check over a rolling window ($W = 10$ ticks) on `ec_ms_cm` and `ph`:
     - *Drift / Bio-Fouling signature:* Measured `ec_ms_cm` exhibits either monotonic/step divergence beyond nominal bounds (`> 2.8` or `< 1.0`) or zero-variance flatline (`std < 0.002` over window) **while** plant bio-signals remain healthy (`fv_fm >= 0.76`, `cwsi <= 0.25`, `stem_strain_um` nominal, positive PSA slope).
     - *Response:* Emits `Sensor Calibration / Bio-Fouling Fault`, drops that probe's **Trust Confidence** badge (e.g., `98% -> 25%`), prevents false Salinity Distress alarms, and substitutes a **1D Kalman-filtered Soft-Sensor estimate** tracked from prior valid EC + water/transpiration mass-balance dynamics.
3. **Phenological & Harvest-Window Estimator:**
   - Accumulates `GDD = sum(max(0, T_mean - T_base))` (default leafy crop $T_{\text{base}} = 4^\circ\text{C}$, target maturity $\text{GDD}_{\text{target}}$) and cumulative `DLI`.
   - Assimilates observed CV `PSA` into a logistic biomass growth model using a scalar Kalman gain update (`x_hat = x_pred + K * (psa_observed - psa_expected)`), projecting `Days to Harvest` and `Projected Edible Biomass (g)` dynamically (slowing down ETA under real stress, staying unaffected by false probe drift!).

### 5.5 4-Panel Mission Control UI & Live Demo Controls
Single-page web dashboard served at `http://localhost:8000` over WebSocket:
- **Header & Demo Bar:** Live Connection Badge (`LINK ONLINE` / `BLACKOUT — EDGE BUFFERING`), Queue Depth & Last Compressed Packet Size (`e.g., 462 bytes`), Input Mode selector (`Dataset Time-Lapse`, `Webcam Live`, `ESP32 Serial + Sim`), plus interactive demo buttons:
  1. **Toggle Link Blackout** (pauses remote sync, continues edge diagnostics, shows queued packets accumulating in SQLite, replays backlog smoothly on reconnect).
  2. **Inject High-$\text{CO}_2$ Calcium Lock** (elevates $\text{CO}_2 > 1200\text{ ppm}$, drops VPD $< 0.45\text{ kPa}$, keeps EC normal, switches/updates inner-leaf tipburn CV mask, triggers Calcium-Lock diagnosis).
  3. **Inject EC Probe Bio-Fouling Drift** (ramps/corrupts raw EC reading while $F_v/F_m$ and CWSI stay healthy -> triggers Probe Drift Fault, drops Probe Trust badge, engages Kalman Soft-Sensor EC line without firing false salinity alarm).
  4. **Inject Root Hypoxia / Waterlogging** (drops DO $< 5\text{ mg/L}$ / spikes substrate VWC $> 80\%$ + $F_v/F_m$ crash + CWSI spike -> triggers Root Hypoxia diagnosis) and **Reset Healthy**.
- **Panel 1 — Canopy Digital Twin & Growth Curve:** Side-by-side Raw Leaf Image vs. ExG + Inner/Outer Zone Mask, live PSA growth curve vs. expected logistic curve, GDD & Harvest ETA readout.
- **Panel 2 — Plant Physiology Radar & Gauges:** Live radar/gauges for `CWSI`, `Fv/Fm`, `VPD`, `DLI`, and `CO2`.
- **Panel 3 — Root-Zone Telemetry & Probe Trust Badges:** Time-series plots for `VWC`, `DO`, `EC` (showing raw vs. Kalman Soft-Sensor dashed line during drift), `pH`, `NO3-`/`Ca2+` with `Probe Health Confidence %` and source badges (`CV LIVE` / `SIM` / `USB` / `SIM OVERRIDE`).
- **Panel 4 — Diagnostic & Blackout Event Log:** Plain-English root-cause diagnosis card with recommended actuation, plus real-time Queued vs. Synced packet log and expandable `< 1 KB` compressed JSON packet inspector.

---

## 6. What Is Left to the Builder

- Exact directory layout inside `c:\Users\VICTUS\Downloads\Soil athon 2026\app\` and dependency manifest (`pyproject.toml` / `requirements.txt`).
- Choice of frontend asset delivery (zero-build modern HTML/CSS/ESM Chart.js+SVG served directly from FastAPI vs. Vite React build — zero-build single-server FastAPI + vanilla JS/Canvas/Chart.js avoids Node toolchain issues on stage).
- Exact tuning of biophysical simulator differential/response curves, Kalman filter noise covariances ($Q, R$), and creation/sourcing of clean sample plant rosette images (e.g., healthy vs. inner-leaf tipburn vs. wilted frames) if no physical plant/webcam is pointed at the laptop during testing.
- Optional Arduino/ESP32 serial sketch (`esp32_sensor_node.ino`) reading DHT22/BME280 + capacitive soil moisture + LDR over USB serial JSON lines.
