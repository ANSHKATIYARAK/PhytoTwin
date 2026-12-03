# PhytoTwin: 10-Slide Final Presentation Deck
> **Theme:** *Remote Monitoring of Plant Growth: Sensor-Based and Advanced Technologies*  
> **Project:** PhytoTwin — Physics-Informed Edge-to-Remote Plant Growth Digital Twin  
> **Structure:** Slides 1–5 (Compressed Concept, Why, What We Use, How It Works) | Slides 6–10 (In-Depth Datasets, Empirical Results, Figures & Scientific Validation)  
> **Repository:** [https://github.com/ANSHKATIYARAK/PhytoTwin](https://github.com/ANSHKATIYARAK/PhytoTwin)

---

## Slide 1: PhytoTwin — Remote Plant Growth Monitoring from CEA to Space
**Visual Layout:** Hero title banner + 3-pillar summary strip (Edge Vision · Biophysical Digital Twin · Delay-Tolerant Sync) + 4-panel Mission Control UI screenshot.

### On-Slide Bullet Points
- **Topic:** *Remote Monitoring of Plant Growth: Sensor-Based & Advanced Technologies* (Soil-Thon 2026).
- **Mission Context:** High-precision crop monitoring for **Controlled-Environment Agriculture (CEA)**, remote field substrates, and **closed-loop Lunar/Martian plant habitats** (modeled on NASA's ISS Advanced Plant Habitat).
- **Core Idea:** Replace fragile, single-sensor threshold alarms and heavy video streams with a **1 Hz offline Edge Digital Twin** that fuses **computer vision**, **plant biophysics**, and **self-healing soft-sensing** into **200-byte delay-tolerant packets**.
- **Key Takeaway:** Keep plants alive autonomously during **probe biofouling**, **multi-stress overlap**, and **communication blackouts**.

### Speaker Notes
> "Good morning/afternoon. Our project, **PhytoTwin**, addresses *Remote Monitoring of Plant Growth* for both Earth-based precision greenhouses and extraterrestrial habitats. Instead of streaming heavy video or trusting raw probe numbers blindly, PhytoTwin runs a lightweight, physics-informed Digital Twin directly at the edge—diagnosing hidden plant stress in real time and syncing ultra-compact 200-byte health packets even across severe communication blackouts."

---

## Slide 2: Why Existing Systems Fail — The Problem & Motivation
**Visual Layout:** Split comparison diagram — *Left:* "Identical Symptom Trap" (4 distinct causes producing wilted/yellow leaves); *Right:* "Why Thresholds & Raw Video Break".

### On-Slide Bullet Points
- **1. The "Identical Symptom Trap":** High-$\text{CO}_2$ calcium-lock tipburn, root hypoxia, drought, and salinity all cause stomatal closure and leaf stress—yet **opposite treatments** (adding fertilizer to a calcium-locked plant worsens osmotic burn).
- **2. Sensor Drift & Biofouling:** Submerged Electrical Conductivity (EC) and pH probes foul with biofilm/salts, causing false high-EC alarms and **toxic fertilizer overdosing** without human recalibration.
- **3. Lighting Vulnerability of Pure Vision:** Leaf-color AI alone degrades sharply outside controlled studio lighting (validated empirically in Experiment 2).
- **4. Bandwidth & Blackout Bottlenecks:** Streaming 720p video ($\sim 2.45\text{ MB/frame}$) fails in rural farms and across 4–24 minute Mars-to-Earth communication delays/blackouts.

### Speaker Notes
> "Why do conventional smart-farm dashboards fail? Four reasons. First, different stresses look alike: a plant with calcium lockout from stagnant humid air looks stressed just like a salt-burned plant, so single-sensor thresholds trigger the wrong pump. Second, root probes foul over time and lie. Third, pure camera AI breaks under harsh field lighting. Fourth, remote sites and space habitats cannot stream megabytes of raw video across intermittent links."

---

## Slide 3: Our Concept & Tech Stack — What PhytoTwin Uses
**Visual Layout:** Layered hardware-to-software architecture stack with clear provenance badges (`USB ESP32`, `CV DATASET / LIVE`, `BIOPHYSICAL SIM`).

### On-Slide Bullet Points
- **Perception & Hardware Layer:**
  - Overhead RGB camera (supports live webcam, 32-day time-lapse, or KOMATSUNA ground-truth feeds).
  - Optional **ESP32 USB-Serial Node** ([`esp32_sensor_node.ino`](firmware/esp32_sensor_node/esp32_sensor_node.ino)): DHT22 (Air Temp/RH), capacitive soil VWC, LDR light (PPFD), plus 3 closed-loop actuators (irrigation valve, canopy fan PWM, aeration pump).
  - Coupled **Biophysical Simulator** supplies or augments laboratory channels (DO, $F_v/F_m$, EC, $\text{CO}_2$, CWSI) with strict **per-channel provenance tagging**.
- **Edge Compute & Software Stack:**
  - **FastAPI + WebSocket** 1 Hz runtime ([`app/main.py`](app/main.py)), **OpenCV + NumPy** vectorized CV ([`app/cv_pipeline.py`](app/cv_pipeline.py)).
  - **SQLite WAL** local database + `zlib` (level 9) wire compactor ([`app/database.py`](app/database.py), [`app/telemetry.py`](app/telemetry.py)).
  - **Zero-CDN 4-Panel Dashboard** with locally vendored Chart.js (`100%` offline capable).

### Speaker Notes
> "Here is what we use. On the sensing side, PhytoTwin combines a standard overhead RGB camera with an ESP32 microcontroller node and a coupled biophysical simulation engine—always tagging every single metric with its exact source so simulated channels are never confused with live hardware. Everything runs locally on a FastAPI and OpenCV/NumPy edge backend with a zero-internet SQLite store and a 4-panel Mission Control UI."

---

## Slide 4: How It Works (Part A) — Two-Loop Architecture & Radial Vision Zoning
**Visual Layout:** *Left:* Two-Loop Mermaid/block flow (`Loop 1: 1 Hz Offline Edge` vs `Loop 2: Delay-Tolerant Sync`); *Right:* Annotated canopy overlay image showing outer contour, $0.45\,R_{\max}$ inner circle, amber chlorosis, and crimson necrosis.

### On-Slide Bullet Points
- **Two-Loop Edge-to-Remote Architecture:**
  - **Loop 1 (1 Hz Local Edge, 100% Offline):** Captures frame + telemetry → runs physics, CV, Kalman soft-sensor, and diagnostics → logs to SQLite (`edge_store.db`) and dispatches safe actuator commands locally.
  - **Loop 2 (Delay-Tolerant Sync):** Packs compact JSON state → compresses via `zlib` (`< 1 KB`) → buffers in an atomic SQLite FIFO queue during blackouts → replays chronologically when link returns.
- **Lightweight Edge Computer Vision (`~1 ms/frame`):**
  - **ExGR + CIELAB Fusion:** $\text{ExGR} = 3g - 2.4r - b$ + CIELAB $a^*/b^*$ hole-filling extracts **Projected Shoot Area ($\text{PSA}$)** and compactness without heavy GPU models.
  - **Nutrient Mobility Zoning ($0.45\,R_{\max}$):** Splits canopy around its moment centroid into **Inner Young Core** ($r < 0.45\,R_{\max}$, immobile $\text{Ca}^{2+}$ tipburn) and **Outer Mature Perimeter** ($r \ge 0.45\,R_{\max}$, mobile $\text{N}/\text{P}/\text{K}$ chlorosis/necrosis).

### Speaker Notes
> "How does it work? PhytoTwin splits execution into two loops: Loop 1 runs locally at 1 Hz even if the internet is completely cut off; Loop 2 only sends sub-kilobyte compressed summaries and queues them in SQLite FIFO storage during blackouts. On the vision side, instead of heavy deep learning, we run sub-millisecond ExGR + CIELAB segmentation and split the rosette at 45% of its radius—because plant physiology tells us mobile nutrients like nitrogen fail on outer old leaves first, while immobile calcium fails on inner young shoots."

---

## Slide 5: How It Works (Part B) — Biophysical Coupling, Kalman Soft-Sensor & Diagnostics
**Visual Layout:** Flow diagram of `Environment (VPD, PPFD, CO2)` + `Plant Bio-Signals (CWSI, Fv/Fm, Zoning)` → `Adaptive 1D Kalman Gate` → `6-Regime Decision Tree` → `Harvest ETA`.

### On-Slide Bullet Points
- **First-Principles Biophysical Coupling ([`app/physics.py`](app/physics.py)):**
  - Computes **VPD** (Magnus–Tetens), **Reference Evapotranspiration $\text{ET}_0$** (FAO-56 Penman–Monteith), **Crop Water Stress Index (CWSI)**, and **Daily Light Integral (DLI)**.
- **"Plant-as-Sensor" Adaptive 1D Kalman Soft-Sensor ([`app/diagnostics.py`](app/diagnostics.py)):**
  - Cross-checks EC/pH probe variance, drift, and innovation against plant health ($F_v/F_m \ge 0.75$, $\text{CWSI} \le 0.28$, stem strain $\ge -4.0\,\mu\text{m}$).
  - If a probe drifts or flatlines while the plant is healthy, **Kalman measurement gating rejects the faulty probe** and propagates the clean biophysical state estimate (`probe_trust_pct` drops smoothly).
- **6-Regime Multimodal Classifier & Harvest Assimilator:**
  - Disambiguates `NOMINAL`, `HIGH_CO2_CALCIUM_LOCK`, `ROOT_HYPOXIA`, `SUBSTRATE_DROUGHT`, `OSMOTIC_SALINITY`, and `PROBE_FOULING_FAULT`.
  - Fuses GDD/DLI phenology + CV $\text{PSA}$ via a Verhulst–Pearl scalar Kalman filter to forecast **Days-to-Harvest** and **Biomass (g)**.

### Speaker Notes
> "In the diagnostic core, we couple FAO-56 Penman-Monteith physics with an innovation-gated 1D Kalman soft-sensor. If the EC probe drifts upward or freezes, PhytoTwin checks the plant itself—if photosynthesis (Fv/Fm) and canopy temperature (CWSI) show the plant is happy, the Kalman filter isolates the probe instead of dumping acid or blocking nutrients. Finally, a 6-state multimodal classifier disambiguates stresses and feeds a logistic Kalman assimilator to predict harvest day and biomass."

---

## Slide 6: Comprehensive Dataset Portfolio — 13 Open-Access Datasets Used
**Visual Layout:** Clean 3-column grouped matrix covering all 13 datasets stored in `datasets/` and verified via `datasets/MANIFEST.json`.

### On-Slide Bullet Points
| Domain | Dataset (Citation / DOI) | Scale & Exact Role in PhytoTwin |
| :--- | :--- | :--- |
| **Canopy CV & Growth** | **1. KOMATSUNA RGB-D** (Uchiyama et al., ICCVW 2017)<br>**2. Hydroponic Lettuce 32-Day** (`ic/lettuce-dataset-1`) | **300** pixel-masked RGB-D frames (Exp 1 IoU/latency)<br>**32** daily frames + `sensors.tsv` (Exp 1 logistic fit) |
| **Foliar Stress RGB** | **3. Lettuce-NPK** (Lewis et al.)<br>**4. PlantVillage** (`arXiv:1511.08060`)<br>**5. PlantDoc** (Singh et al., ACM COMPASS 2019) | **57** hydroponic FN/-N/-P/-K frames (Exp 2)<br>**100** controlled lab leaf frames (Exp 2)<br>**45** wild outdoor sunlit frames (Exp 2 stress test) |
| **Greenhouse Climate** | **6. Wageningen AGC 2022** (Wageningen Univ. / Koidra) | **75,551** 5-min rows across 6 compartments + harvest tipburn & fresh weight (Exp 4) |
| **Root, Ion & Bio-Telemetry** | **7–13. Seven Peer-Reviewed Zenodo Datasets** (`18023932`, `17794636`, `20394352`, `18958752`, `15185308`, `19386720`, `8410252`) | **240** real soil EC/WC ticks for Kalman drift test (Exp 3); plus ion dosing, spectral DLI, ventilation $r_a$, drought decoupling, early salt biomarkers, and 3D harvest mass calibration |

### Speaker Notes
> "Every result we are about to show is grounded in 13 real open-access academic datasets committed and checksummed in our repository—not toy data. For vision and growth, we used KOMATSUNA, a 32-day hydroponic lettuce time-lapse, Lettuce-NPK, PlantVillage, and wild outdoor PlantDoc images. For climate-induced tipburn, we analyzed 75,551 rows from the Wageningen Autonomous Greenhouse Challenge. And for root-zone EC drift, nutrient kinetics, and drought physics, we used seven peer-reviewed Zenodo datasets."

---

## Slide 7: Results (Exp 1 & 2) — Edge CV Segmentation, Growth & Foliar Stress
**Visual Layout:** Embed [`evaluation/figures/fig1_cv_komatsuna_growth.png`](evaluation/figures/fig1_cv_komatsuna_growth.png) + compact results table from [`evaluation/tables/exp1_cv_segmentation.csv`](evaluation/tables/exp1_cv_segmentation.csv) & [`exp2_foliar_stress.csv`](evaluation/tables/exp2_foliar_stress.csv).

### On-Slide Bullet Points
- **Experiment 1 — KOMATSUNA Canopy Segmentation (`n = 300` masks):**
  - **ExGR + CIELAB Fusion (PhytoTwin):** **0.8558 IoU** ($\pm 0.0595$), **0.9212 Dice F1**, **0.9419 Precision**, **0.9057 Recall**, **PSA $R^2 = 0.9982$** at **$1.38\text{ ms/frame}$** (1.04–1.38 ms range vs. 0.67 ms ExGR / 1.18 ms ExG).
- **Experiment 1 — 32-Day Hydroponic Lettuce Growth Trajectory:**
  - Tracked $\text{PSA}$ from **$1.10\text{ cm}^2$ (Day 2)** to **$76.39\text{ cm}^2$ (Day 31)**; Verhulst–Pearl 3-parameter logistic fit achieved **$R^2 = 0.9385$** ($A_{\max} = 77.92\text{ cm}^2, r = 0.25\text{ day}^{-1}$).
- **Experiment 2 — Foliar Stress Discrimination (1,000-Sample Bootstrap 95% CI):**
  - **Lettuce Healthy vs. `-N` Chlorosis:** $\text{ROC-AUC} = \mathbf{0.9597}$ `[0.9028–0.9972]`
  - **Lettuce Healthy vs. `-K` Necrosis:** $\text{ROC-AUC} = \mathbf{1.0000}$ `[1.0000–1.0000]` *(clean studio contrast)*
  - **PlantVillage Healthy vs. Leaf Scorch:** $\text{ROC-AUC} = \mathbf{0.9750}$ `[0.9200–1.0000]`
  - **PlantDoc Wild Outdoor Crops:** $\text{ROC-AUC} = \mathbf{0.6493}$ `[0.3819–0.8646]` → **proves RGB alone fails in harsh outdoor light, validating multimodal fusion.**

### Speaker Notes
> "In Experiment 1 on 300 KOMATSUNA frames, our ExGR + CIELAB fusion achieves 0.8558 IoU, 0.9212 Dice, and 0.9982 area correlation in just ~1.4 milliseconds per frame—fast enough for any low-power edge CPU. Across the 32-day lettuce time-lapse, our logistic growth fit hits R² = 0.9385. In Experiment 2, CIELAB stress detection achieves 0.96 to 1.00 ROC-AUC under controlled indoor lighting, but drops to 0.6493 on wild outdoor PlantDoc photos—which is our empirical proof that cameras alone are insufficient and must be fused with biophysical sensors."

---

## Slide 8: Results (Exp 3) — Adaptive Kalman Soft-Sensor Under Probe Drift
**Visual Layout:** Embed [`evaluation/figures/fig2_kalman_soft_sensor.png`](evaluation/figures/fig2_kalman_soft_sensor.png) + comparison table (`Raw` vs `EMA` vs `PhytoTwin Kalman`).

### On-Slide Bullet Points
- **Benchmark Setup:** **240 consecutive real field ticks** from **Zenodo `10.5281/zenodo.18023932`** (`Port1_EC/WC`, idx `102..342`) subjected to gradual linear calibration ramp drift ($+0.024\text{ mS/cm}$ per tick + Gaussian noise) and frozen flatline while plant physiology remains nominal.
- **Empirical Comparison:**
  | Metric | Raw Sensor | EMA Filter | PhytoTwin Kalman Soft-Sensor |
  | :--- | :---: | :---: | :---: |
  | **Drift Tracking RMSE** | $1.1019\text{ mS/cm}$ | $1.0050\text{ mS/cm}$ | **$0.5512\text{ mS/cm}$ (-50.0%)** |
  | **False Salinity Alarm Rate** | $54.44\%$ | $44.44\%$ | **$0.00\%$ (Eliminated)** |
  | **True Salinity Anomaly Recall** | $100.0\%$ | $100.0\%$ | **$100.0\%$** |
- **Smooth Filter Dynamics:** Sensor trust score decays progressively from **$73.5\%$ (nominal)** to **$64.8\%$ (faulted)** across the early ramp before crossing the statistical isolation gate ($R_{\text{eff}} \rightarrow 10,000$), avoiding chattering or premature false trips.

### Speaker Notes
> "In Experiment 3, we took 240 real soil EC readings from Zenodo 18023932 and injected a realistic gradual biofouling ramp plus a frozen flatline. A raw sensor or standard EMA filter triggers false salinity alarms 44% to 54% of the time. PhytoTwin's adaptive Kalman soft-sensor cuts RMSE in half to 0.5512 mS/cm, achieves 0.00% false salinity alarms, and still retains 100% recall when real salinity stress occurs."

---

## Slide 9: Results (Exp 4) — Wageningen AGC 2022 Tipburn & 600-Trial Ablation
**Visual Layout:** Embed [`evaluation/figures/fig3_agc2022_calcium_lock_ablation.png`](evaluation/figures/fig3_agc2022_calcium_lock_ablation.png) + AGC compartment comparison + confusion matrix highlights.

### On-Slide Bullet Points
- **Part A — Real Greenhouse Proof (Wageningen AGC 2022, `75,551` rows across 6 compartments):**
  - **`Koala` Compartment:** Highest High-$\text{CO}_2$ + Low-VPD exposure (**$27.14\%$** of season) → severe harvest tipburn score of **$4.00 / 5.0$**.
  - **`Reference` Compartment:** Minimal calcium-lock risk (**$0.05\%$**) → clean harvest score of **$1.06 / 5.0$**.
  - **`CVA` Fresh Biomass Fit:** Logistic growth curve fit achieved **$R^2 = 0.9938$** ($319.5\text{ g}$ final fresh weight).
- **Part B — 600-Trial Noisy Multi-Stress Ablation (with Gaussian noise + 14–17% boundary overlap):**
  - **Single-Sensor Threshold Baseline:** **$77.33\%$** accuracy (confuses hypoxia with salinity; misses calcium lock).
  - **PhytoTwin Multimodal Engine:** **$91.83\%$ accuracy** (**Macro $F_1 = 0.9232$**), with **$0.989\text{–}1.000$ precision** across all 5 fault/stress classes and **$100\%$** detection of probe fouling.
  - *Conservative Safety Design:* Boundary false negatives (17 Ca-lock, 14 hypoxia, 9 drought, 8 salinity) stay in `HEALTHY_NOMINAL` to **guarantee zero false-positive pump dumps**.

### Speaker Notes
> "Experiment 4 has two halves. First, on 75,551 real greenhouse rows from Wageningen AGC 2022, the Koala compartment spent 27.14% of the season in high-CO2, low-VPD conditions and suffered a 4.00 tipburn score, whereas Reference had 0.05% risk and a 1.06 clean score—proving calcium lock is a microclimate transport failure. Second, in a 600-trial ablation with realistic sensor noise and overlapping boundaries, single-sensor thresholds drop to 77.33% accuracy, while PhytoTwin reaches 91.83% accuracy and 0.9232 Macro-F1 with near-1.000 precision on every stress class."

---

## Slide 10: Results (Exp 5), Scientific Honesty & Live System Verification
**Visual Layout:** Embed [`evaluation/figures/fig4_dtn_compression_blackout.png`](evaluation/figures/fig4_dtn_compression_blackout.png) + DTN table + Honest Limitations & Live Demo callout.

### On-Slide Bullet Points
- **Experiment 5 — Delay-Tolerant Networking (`720` AGC-derived packets, 360s blackout):**
  - **Mean Wire Packet Size:** **$200.1\text{ bytes}$** ($204.0\text{ B}$ max; **$100\% < 1\text{ KB}$**) vs. $267.1\text{ B}$ raw JSON.
  - **Bandwidth Savings:** **$99.992\%$ reduction** — **$12,244\times$ smaller** than a $2.45\text{ MB}$ raw 720p frame (**$4,138\times$ smaller** than an $828\text{ KB}$ JPEG).
  - **Blackout Recovery:** **$360 / 360$** queued packets replayed in strict FIFO order upon reconnect → **$0$ packet loss ($720 / 720$ synced)**.
- **Scientific Honesty & Scope Boundaries:**
  - *Vision:* ExGR (`0.8558` IoU) assumes clean indoor trays; open muddy fields with weeds require deep semantic segmentation.
  - *Kalman Soft-Sensor:* Acts as a **temporary fail-safe bridge** until physical probe cleaning/recalibration—not a permanent replacement.
  - *Hardware Prototype:* ESP32 wires physical DHT22, VWC, and light + 3 relays; DO and $F_v/F_m$ run via dataset/biophysical simulation in this prototype.
- **Software Readiness:** **13/13 `pytest` tests passing**, **`ruff` clean**, live 100% offline **Mission Control UI** ready at `http://127.0.0.1:8000`.

### Speaker Notes
> "Finally, Experiment 5 validates our Delay-Tolerant Networking across 720 packets and a 360-second simulated blackout. Each zlib-compressed packet averages just 200.1 bytes—over 12,000 times smaller than raw 720p video—with zero packet loss after link recovery. We also stay transparent about our limits: ExGR works on clean indoor trays rather than weedy fields, the Kalman soft-sensor is a temporary bridge before probe maintenance, and our prototype ESP32 reads core climate/moisture/light channels while DO and Fv/Fm come from our biophysical engine. All 13 automated tests pass, and our offline dashboard is ready for live demonstration. Thank you!"
