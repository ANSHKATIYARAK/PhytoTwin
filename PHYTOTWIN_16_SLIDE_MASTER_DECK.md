# PhytoTwin: 8-Slide Core Stage Pitch + Hyperlinked Q&A Appendix (17 Slides Total)
> **Theme:** *Remote Monitoring of Plant Growth: Sensor-Based and Advanced Technologies*  
> **Event:** Soil-Thon 2026 · **Thursday, 3 Dec, 10:00 AM · Room PRP516 · Strict 5-Minute Limit**  
> **Project:** PhytoTwin — Physics-Informed Edge-to-Remote Plant Growth Digital Twin  
> **Repository:** [https://github.com/ANSHKATIYARAK/PhytoTwin](https://github.com/ANSHKATIYARAK/PhytoTwin)

### ⏱️ 5-Minute Stage Delivery Plan (`4 min 30 sec` Total + `30 sec` Buffer)
| Stage Slot | Slide | Topic | Time |
| :--- | :---: | :--- | :---: |
| **Main Deck (1/8)** | [Slide 1](#slide-1-title--core-agronomic-mission) | Title, Theme & Space/CEA Mission Hook | `0:25` |
| **Main Deck (2/8)** | [Slide 4](#slide-4-the-4-fatal-flaws-of-existing-farm-iot--monitoring-systems) | 4 Fatal Flaws of Current Farm IoT | `0:35` |
| **Main Deck (3/8)** | [Slide 5](#slide-5-the-identical-symptom-trap--why-single-sensors-fail) | Identical Symptom Trap + Space Boundary-Layer Physics | `0:35` |
| **Main Deck (4/8)** | [Slide 6](#slide-6-industry-benchmark--phytotwin-vs-traditional-methods) | PhytoTwin vs. Traditional Industry Methods | `0:35` |
| **Main Deck (5/8)** | [Slide 8](#slide-8-two-loop-delay-tolerant-edge-to-remote-architecture) | Two-Loop Edge-to-Remote Architecture (`200.1 B` DTN) | `0:35` |
| **Main Deck (6/8)** | [Slide 9](#slide-9-edge-computer-vision--spatial-radial-leaf-zoning) | Edge CV (`1.38 ms`) & $0.45\,R_{\max}$ Radial Zoning | `0:30` |
| **Main Deck (7/8)** | [Slide 10](#slide-10-biophysical-coupling--plant-as-sensor-kalman-soft-sensor) | Penman–Monteith + "Plant-as-Sensor" Kalman Gate | `0:30` |
| **Main Deck (8/8)** | [Slide 17](#slide-17-scientific-honesty-verification-status--live-demo) | Results Snapshot, Fail-Safes & **45-Sec Live Demo** | `1:05` |

### 🔗 Hyperlinked Q&A Appendix (Jump Straight Here When Judges Ask)
- **Agronomic Context & Sensing Tiers:** [Slide 2 (3 Dimensions)](#slide-2-what-are-we-truly-monitoring-destructive-vs-continuous) · [Slide 3 (3 Sensing Tiers)](#slide-3-state-of-the-art--the-three-tiers-of-agricultural-sensing)
- **Hardware, Power & 6-Regime Matrix:** [Slide 7 (Stack, Provenance & Power Budget)](#slide-7-introducing-phytotwin--plant-centered-digital-twin--stack) · [Slide 11 (6-Regime Matrix & Harvest ETA)](#slide-11-6-regime-diagnostic-engine--harvest-assimilator)
- **Empirical Evidence & Figures (`fig1`–`fig4`):**
  - [Slide 12 (13 Open-Access Datasets)](#slide-12-qa-defense-1-what-data-did-you-use-is-it-real-or-toy-data)
  - [Slide 13 (`fig1`: CV `0.8558` IoU & PlantDoc `0.6493` AUC)](#slide-13-qa-defense-2-why-no-deep-learning-does-cv-hold-up-outdoors)
  - [Slide 14 (`fig2`: Kalman `0.00%` False Alarms on Zenodo)](#slide-14-qa-defense-3-how-do-you-prove-kalman-stops-false-alarms-without-missing-real-salinity)
  - [Slide 15 (`fig3`: AGC 2022 `Koala` `27.14%` & `91.83%` Ablation)](#slide-15-qa-defense-4-does-calcium-lock-happen-in-real-farms-isnt-100-ablation-accuracy-unrealistic)
  - [Slide 16 (`fig4`: `200.1 B` DTN, `12,244×` Savings & Hardware Scope)](#slide-16-qa-defense-5-what-happens-during-blackouts--what-is-real-hardware-vs-simulated)

---

# PART I: THE PROBLEM IN DETAIL (SLIDES 1–5)

---

## Slide 1: Title & Core Agronomic Mission
**Visual Layout:** Hero banner showing a healthy leafy rosette under an overhead sensor/camera rig + bottom tagline: *"Moving Agriculture from Crisis Management to Pre-Symptomatic Crop Health"*.

### On-Slide Bullet Points
- **Topic:** *Remote Monitoring of Plant Growth: Sensor-Based and Advanced Technologies for Precision Cultivation* (Soil-Thon 2026).
- **Mission Scope:** Terrestrial Controlled-Environment Agriculture (CEA), remote substrate farming, and **closed-loop Lunar/Martian plant habitats** (modeled on NASA's ISS Advanced Plant Habitat), where sealed cabins run at **$1,000\text{–}4,000\text{ ppm }\text{CO}_2$** (vs. $\sim 420\text{ ppm}$ on Earth) and reduced gravity (**$0.16g$ Moon, $0.38g$ Mars**) suppresses convective airflow.
- **The Central Truth:** By the time a crop shows visible yellowing, wilting, or tipburn, irreversible yield loss has already occurred.
- **Our Premise:** Remote monitoring must decode the **real-time physiological language** of the plant—non-invasively, offline-first, and immune to faulty probes.

### Speaker Notes
> "Respected judges and faculty. In agriculture, every grower knows one painful truth: by the time a leaf visibly turns yellow or wilts, the yield is already lost. Our project, PhytoTwin, approaches Remote Monitoring of Plant Growth from a plant-physiology-first perspective—listening to transpiration, root uptake, and canopy microclimate in real time across Earth greenhouses and deep-space plant habitats."

---

## Slide 2: What Are We Truly Monitoring? (Destructive vs. Continuous)
**Visual Layout:** 3-Dimension Plant Growth Diagram (Morphology + Physiology + Root Zone) contrasted against a "Traditional Destructive Sampling" box.

### On-Slide Bullet Points
- **Limitations of Traditional Agronomic Sampling:**
  - Measuring biomass or leaf area historically required **destructive harvesting**, leaf scanning, and 48-hour oven drying—destroying the sample and preventing continuous feedback.
- **The 3 Synchronized Dimensions of True Remote Monitoring:**
  1. **Morphological Expansion:** Projected Shoot Area ($\text{PSA}$ in $\text{cm}^2$), compactness, and daily growth velocity ($\Delta A / \Delta t$).
  2. **Internal Physiological Vigor:** Stomatal conductance ($g_s$), transpiration rate ($T_r$), canopy cooling (CWSI), and Photosystem II efficiency ($F_v/F_m$).
  3. **Root-Zone Dynamics:** Volumetric Water Content (VWC), Dissolved Oxygen (DO), Electrical Conductivity (EC), pH, and ion uptake.

### Speaker Notes
> "When we say 'remote plant growth monitoring,' what are we actually measuring? Traditional methods cut and dry plants, which kills the subject. True non-invasive monitoring must track three layers simultaneously: physical canopy expansion, internal physiological vigor like stomatal cooling and photosynthesis, and root-zone water and nutrient uptake. Watching only one layer gives an incomplete and misleading picture."

---

## Slide 3: State of the Art — The Three Tiers of Agricultural Sensing
**Visual Layout:** 3-column comparative sensing stack (`Root-Zone` | `Atmospheric / Microclimate` | `Proximal Plant-as-Sensor`).

### On-Slide Bullet Points
| Tier 1: Root-Zone / Soil Sensing | Tier 2: Atmospheric / Microclimate | Tier 3: Crop Proximal ("Plant-as-Sensor") |
| :--- | :--- | :--- |
| • Capacitive Moisture (VWC)<br/>• Bulk Electrical Conductivity (EC)<br/>• Glass / ISFET pH Probes<br/>• Optical Dissolved Oxygen (DO)<br/>• Root-Zone Temperature | • Vapor Pressure Deficit (VPD)<br/>• PAR / PPFD Light Intensity<br/>• Daily Light Integral (DLI)<br/>• Air Temperature & RH<br/>• Ambient $\text{CO}_2$ Concentration | • Canopy Thermography (CWSI)<br/>• Chlorophyll Fluorescence ($F_v/F_m$)<br/>• Stem Micro-Strain (Turgor)<br/>• Top-Down Computer Vision ($\text{PSA}$, ExGR, CIELAB) |

- **Key Insight:** Root sensors measure *availability*, climate sensors measure *evaporative pull*, and proximal biosensors measure the plant's *actual biological response*.

### Speaker Notes
> "Modern precision agriculture uses three tiers of sensing: root-zone probes tell us what water and ions exist; microclimate sensors tell us the evaporative pull—specifically Vapor Pressure Deficit; and proximal plant sensors measure how the crop actually reacts. Yet simply buying all these sensors does not solve crop failure, because current IoT systems suffer from four critical flaws."

---

## Slide 4: The 4 Fatal Flaws of Existing Farm IoT & Monitoring Systems
**Visual Layout:** 4-quadrant failure breakdown with timeline & probe-fouling illustrations.

### On-Slide Bullet Points
- **1. The 48-Hour Silent Damage Window:**
  - Day 1 (DO drops) $\rightarrow$ Day 2 (Root ATP & aquaporins stall) $\rightarrow$ Day 3 (Transpiration halts) $\rightarrow$ Day 4 (Visible wilting). Up to **$40\%$ permanent biomass loss** occurs *before* human eyes or basic RGB cameras react.
- **2. Chemical Blindness of Bulk EC:**
  - Two nutrient tanks can both read $\text{EC} = 2.0\text{ mS/cm}$—one rich in $\text{NO}_3^-/\text{K}^+$, the other poisoned by accumulated $\text{Na}^+/\text{Cl}^-$. Bulk conductivity cannot distinguish healthy ions from toxic salts.
- **3. Electrochemical Biofouling & Probe Drift:**
  - Submerged EC and pH probes coat with biofilm and mineral scale, causing **calibration drift** or **ADC flatlining**. Blind PID controllers misread drift and **overdose fertilizer**, burning roots.
- **4. Bandwidth Blackouts & Lighting Fragility:**
  - Streaming 720p video ($\sim 2.45\text{ MB/frame}$) crashes rural cellular links and fails across 4–24 min Mars-to-Earth blackouts; meanwhile, pure RGB vision degrades sharply under harsh outdoor sunlight.

### Speaker Notes
> "Here are the four fatal flaws of current farm IoT. First, visible wilting lags internal stress by up to 48 hours—causing 40% irreversible yield loss. Second, bulk EC meters are chemically blind to toxic salt buildup. Third, submerged probes foul with biofilm and drift, tricking controllers into toxic overdosing. Fourth, raw video streams fail over intermittent remote or space links, while pure camera AI breaks under uncontrolled sunlight."

---

## Slide 5: The "Identical Symptom Trap" — Why Single Sensors Fail
**Visual Layout:** Central wilting/tipburn plant branching into 4 opposing root causes (`Root Hypoxia`, `Osmotic Salinity`, `High-CO2 Calcium Lockout`, `Substrate Drought`).

### On-Slide Bullet Points
- **Pathological Mimicry:** Four completely different failures produce **identical leaf wilting, stomatal closure, and stress**:
  1. **Root Hypoxia** ($\text{DO} < 3.5\text{ mg/L}$ or waterlogged $\text{VWC} > 80\%$): Roots suffocate $\rightarrow$ **Fix:** *Halt irrigation, maximize aeration*.
  2. **Osmotic Salinity** ($\text{EC} > 2.8\text{ mS/cm}$): Reverse osmotic pull $\rightarrow$ **Fix:** *Dilute with RO/fresh water, lock dosing*.
  3. **High-$\text{CO}_2$ Calcium Lockout** ($\text{CO}_2 > 1200\text{ ppm}$ + $\text{VPD} < 0.45\text{ kPa}$): Zero transpiration stalls xylem $\text{Ca}^{2+}$ delivery to **inner young leaves** despite normal tank EC $\rightarrow$ **Fix:** *Increase fan airflow & dehumidify; DO NOT add fertilizer*.
     - *Space-Habitat Boundary-Layer Physics:* Spacecraft/planetary chambers routinely operate at **$1,000\text{–}4,000\text{ ppm }\text{CO}_2$** (vs. $\sim 420\text{ ppm}$ Earth), and reduced gravity (**$0.16g$ Moon, $0.38g$ Mars**) suppresses buoyancy-driven convection—thickening leaf boundary layers and stalling $\text{Ca}^{2+}$ transport even further (directly mirroring our Wageningen `Koala` finding: **$27.14\%$ high-$\text{CO}_2$/low-VPD risk $\rightarrow 4.00$ severe tipburn**).
  4. **Substrate Drought** ($\text{VWC} < 25\%$, negative stem turgor): Water deficit $\rightarrow$ **Fix:** *Targeted 15s fertigation pulse*.
- **Why Single Sensors Fail:** Confusing Calcium Lockout or Hypoxia for Drought causes a controller to **irrigate or fertilize more**—accelerating crop death.

### Speaker Notes
> "Every agronomist recognizes the Identical Symptom Trap. Root hypoxia, osmotic salinity, drought, and high-CO2 calcium lockout all cause stomatal closure and leaf stress—yet they require opposite remedies. If a greenhouse has abundant calcium in the tank but stagnant humid air, transpiration stops and inner young leaves burn. Adding more fertilizer makes it worse. Only multimodal fusion can disambiguate them."

---

# PART II: OUR SOLUTION — INDUSTRY BENCHMARK & ARCHITECTURE (SLIDES 6–11)

---

## Slide 6: Industry Benchmark — PhytoTwin vs. Traditional Methods
**Visual Layout:** 5-column comparative matrix highlighting how PhytoTwin bridges the gaps left by conventional agricultural workflows.

### On-Slide Comparison Matrix
| Capability / Dimension | Manual & Destructive Sampling | Traditional Threshold PLC / Timers | Cloud IoT + Raw Video | Pure Deep-Learning RGB AI | **PhytoTwin (Edge Digital Twin)** |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Monitoring Mode & Speed** | Destructive harvest; 24–48 h lab lag | 1D EC/VWC/timer rules; no plant feedback | Continuous stream; high cloud latency | Vision-only; requires GPU / heavy weights | **1 Hz non-invasive edge (`1.38 ms` CV on CPU)** |
| **Probe Biofouling & Drift** | N/A (manual lab assay) | **Fails:** blind dosing burns roots (`54.4%` false alarms) | **Fails:** passes corrupted probe values | Cannot detect root chemistry | **Self-healing Kalman soft-sensor (`0.00%` false alarms)** |
| **Multi-Stress Disambiguation** | Post-mortem diagnosis | **Fails:** confuses Ca-lock, hypoxia & salinity (`77.3%`) | Relies on manual human inspection | **Fails:** drops to `0.649` AUC in wild light | **Multimodal fusion (`91.83%` acc, `0.989–1.000` prec)** |
| **Blackout / Bandwidth Resilience** | Manual field logs | Local timers only (no telemetry history) | **Breaks offline;** `~2.45 MB/frame` raw video | Heavy edge or cloud upload | **`200.1 B` zlib (`12,244×` smaller); `0` loss FIFO sync** |
| **Space / Remote Habitat Fit** | Impossible (consumes crew & crop) | Unsafe without astronaut calibration | Fails across 4–24 min Mars delays | Too brittle without climate physics | **Built for CEA, remote farms & Lunar/Mars** |

### Speaker Notes
> "Before diving into our architecture, here is how PhytoTwin compares directly against the four traditional approaches used in industry today. Manual lab sampling destroys the plant; conventional greenhouse PLCs use blind single-sensor thresholds that overdose fertilizer when an EC probe fouls; cloud-video IoT breaks during connectivity blackouts; and pure deep-learning RGB models degrade in harsh lighting and ignore root chemistry. PhytoTwin unifies all of them into a 1 Hz, offline-capable, self-healing Digital Twin."

---

## Slide 7: Introducing PhytoTwin — Plant-Centered Digital Twin & Stack
**Visual Layout:** Layered architecture diagram + 4-Panel Offline Mission Control UI preview with explicit provenance tags (`USB ESP32`, `CV DATASET / LIVE`, `BIOPHYSICAL SIM`, `SIM OVERRIDE`).

### On-Slide Bullet Points
- **Core Concept:** A **physics-informed, edge-first Digital Twin** that fuses canopy computer vision, FAO-56 biophysics, and root-zone telemetry at **1 Hz**—100% locally without cloud dependency.
- **Hardware & Perception Layer:**
  - Overhead RGB camera (supports live webcam, 32-day time-lapse, KOMATSUNA GT masks, or curated stress feeds).
  - Optional **ESP32 USB-Serial Node** ([`esp32_sensor_node.ino`](firmware/esp32_sensor_node/esp32_sensor_node.ino)): reads DHT22 (Air Temp/RH), capacitive soil VWC, and LDR light (PPFD), and drives 3 closed-loop actuators (irrigation valve, canopy fan PWM, aeration pump).
  - Coupled **Biophysical Simulator** ([`app/telemetry.py`](app/telemetry.py)) provides/augments lab channels (DO, $F_v/F_m$, EC, $\text{CO}_2$, CWSI) with **strict per-channel provenance badges**.
- **Software Stack:** **FastAPI + WebSocket** ([`app/main.py`](app/main.py)), **OpenCV/NumPy**, **SQLite WAL**, `zlib` level-9 wire compaction, and **zero-CDN Chart.js** UI.
- **Edge Compute & Power Budget:**
  - **ESP32 Sensor-Actuator Node** (ESP32 DevKit, DHT22, capacitive VWC, LDR, 3-ch relay/PWM driver): **$< 2.5\text{ W}$** per rack.
  - **Edge Compute Gateway** (Raspberry Pi 4/5 or compact x86 mini-node running `1.38 ms` CPU CV, zero GPU, zero cloud dependency): **$< 10\text{ W}$**.

### Speaker Notes
> "Our solution is PhytoTwin. It combines an overhead RGB camera, an optional ESP32 microcontroller with physical climate/soil sensors and relay actuators, and a coupled biophysical simulation engine—with strict provenance tagging on every single metric so simulated channels are never disguised as hardware. Everything runs on a lightweight FastAPI, OpenCV, and SQLite edge stack with a 100% offline 4-panel dashboard."

---

## Slide 8: Two-Loop Delay-Tolerant Edge-to-Remote Architecture
**Visual Layout:** Left-to-right system flowchart contrasting **Loop 1 (1 Hz Offline Edge)** and **Loop 2 (Delay-Tolerant SQLite FIFO Sync)**.

### On-Slide Bullet Points
- **Loop 1 — Fast Local Edge Loop (1 Hz, 100% Blackout-Immune):**
  1. Ingests frame + sensor vector $\rightarrow$ runs **ExGR/CIELAB CV**, **Penman–Monteith physics**, **Kalman probe monitor**, and **6-regime classifier**.
  2. Persists full state in local **SQLite WAL** (`edge_store.db`, bounded 3,600-tick rolling buffer) and dispatches immediate closed-loop actuator commands locally.
- **Loop 2 — Slow Remote Sync Loop (Delay-Tolerant Networking):**
  1. Compacts state + phenotype + diagnostics into a minimal JSON snapshot (**never transmits raw video frames**).
  2. Compresses via **`zlib` + Base64** to **$\sim 200.1\text{ bytes}$** (`< 1 KB`).
  3. **During Link Blackout:** Buffers packets atomically in SQLite `sync_queue`. **Upon Reconnect:** Flushes backlog in strict **chronological FIFO order** with zero data loss.

### Speaker Notes
> "PhytoTwin separates real-time plant survival from remote reporting using two loops. Loop 1 runs at 1 Hz locally: even if Wi-Fi or a Mars-to-Earth link drops for hours, the edge node keeps diagnosing stress, protecting the crop, and logging to SQLite. Loop 2 never sends heavy images—it compresses the entire plant state into 200-byte zlib packets, queues them in FIFO SQLite storage during blackouts, and replays them chronologically when connectivity returns."

---

## Slide 9: Edge Computer Vision & Spatial Radial Leaf Zoning
**Visual Layout:** Raw canopy image $\rightarrow$ ExGR + CIELAB mask $\rightarrow$ Annotated overlay showing outer contour (green), centroid cross, $0.45\,R_{\max}$ ring (yellow), amber chlorosis, and crimson necrosis.

### On-Slide Bullet Points
- **Zero-GPU Normalized Color Segmentation ([`app/cv_pipeline.py`](app/cv_pipeline.py)):**
  - Computes normalized RGB channels and **Excess Green minus Excess Red**: $\text{ExGR} = 3g - 2.4r - b$.
  - Fuses green seed masks with CIELAB $a^*/b^*$ and HSV yellow-foliage connected components + morphological cleanup $\rightarrow$ extracts **Projected Shoot Area ($\text{PSA}$)** and **Compactness** in **`1.38 ms/frame`** on CPU.
- **Nutrient Mobility Spatial Zoning ($0.45\,R_{\max}$):**
  - Computes canopy centroid $(\bar{x}, \bar{y})$ via spatial moments and $R_{\max} = \text{Percentile}_{95}(d_i)$.
  - **Inner Core ($d_i < 0.45\,R_{\max}$, Young Meristem):** Detects **immobile nutrient** stress ($\text{Ca}^{2+}, \text{B}$ tipburn/necrosis).
  - **Outer Perimeter ($d_i \ge 0.45\,R_{\max}$, Mature Leaves):** Detects **mobile nutrient** translocation ($\text{N}, \text{P}, \text{K}, \text{Mg}$ chlorosis/necrosis).

### Speaker Notes
> "Instead of heavy deep-learning models that require GPUs, our vision pipeline runs vectorized ExGR + CIELAB segmentation in around 1 millisecond per frame. Crucially, we encode plant vascular mobility directly into geometry: we find the rosette centroid and split leaves at 45% of maximum radius. Because calcium is immobile in phloem, inner-core stress flags calcium lockout; because nitrogen and potassium are mobile, outer-perimeter yellowing flags root-zone nutrient or salinity stress."

---

## Slide 10: Biophysical Coupling & "Plant-as-Sensor" Kalman Soft-Sensor
**Visual Layout:** Block diagram showing `VPD / ET0 / CWSI` feeding `plant_healthy` gate $\rightarrow$ `ScalarKalmanProbeMonitor` switching $R_{\text{eff}}$ from `0.02` to `10,000` when probe drifts.

### On-Slide Bullet Points
- **First-Principles Biophysical Equations ([`app/physics.py`](app/physics.py)):**
  - **VPD** (Magnus–Tetens), **Reference $\text{ET}_0$** (FAO-56 Penman–Monteith), **DLI**, **Idso CWSI** ($\Delta T_{\text{canopy}} - \Delta T_{\text{wet}}$), and **Michaelis–Menten** root ion depletion.
- **Cross-Modal "Plant-as-Sensor" Kalman Soft-Sensor ([`app/diagnostics.py`](app/diagnostics.py)):**
  - Tracks rolling 10-tick window variance, monotonic trend delta, innovation $|z_k - \hat{x}_{k|k-1}|$, and out-of-bounds checks on **EC** and **pH** probes.
  - **Biological Truth Gate:** Evaluates `plant_healthy = (Fv/Fm >= 0.75) and (CWSI <= 0.28) and (strain >= -4.0 um)`.
  - **Measurement Isolation:** If EC spikes/drifts or flatlines (`std < 0.002`) *while the plant is healthy*, the Kalman filter **gates out the probe ($K_k \rightarrow 0$)**, propagates the physics prediction, drops `probe_trust_pct`, and **suppresses false salinity dosing**.

### Speaker Notes
> "How do we catch a lying sensor? We use the plant itself as the ground-truth validator. Our Kalman soft-sensor monitors EC and pH for flatlines, step spikes, or monotonic drift. If the probe claims EC is spiking—but the plant's chlorophyll fluorescence (Fv/Fm), canopy cooling (CWSI), and stem turgor are completely healthy—the Kalman filter rejects the probe measurement, drops its trust score, and maintains safe control from biophysical prediction."

---

## Slide 11: 6-Regime Diagnostic Engine & Harvest Assimilator
**Visual Layout:** 4-column Multimodal Diagnostic Decision Table + Dual-Clock Verhulst–Pearl Logistic Harvest Curve.

### On-Slide Diagnostic Matrix & Harvest Forecast
| Regime Code | Key Biophysical & Spatial Triggers | Target Plant/Root Signal | Automated Safe Action |
| :--- | :--- | :--- | :--- |
| `HIGH_CO2_CALCIUM_LOCK` | $\text{CO}_2 > 1200\text{ ppm}$, $\text{VPD} < 0.45\text{ kPa}$, nominal EC, $\text{CWSI} > 0.28$ | **Inner young** meristem stress ($> 1.5\times$ outer) | Fan PWM `85%`, dehumidify; **HOLD dosing** |
| `ROOT_HYPOXIA` | $\text{DO} < 5.0\text{ mg/L}$ (or soil $\text{VWC} > 80\%$), $F_v/F_m < 0.72$, $\text{CWSI} > 0.45$ | Root $\text{O}_2$ starvation + stomatal collapse | **Close irrigation**, air pump `100%`, purge drain |
| `SUBSTRATE_DROUGHT` | $\text{VWC} < 25\%$, $\text{CWSI} > 0.45$, stem strain $< -4.0\,\mu\text{m}$, $\text{DO} \ge 5.0$ | Negative stem turgor contraction | Trigger `15s` targeted fertigation pulse |
| `OSMOTIC_SALINITY` | *(`not ec_probe.fault`)* $\text{EC}_{\text{Kalman}} > 2.8$, $\text{CWSI} > 0.38$, $F_v/F_m < 0.76$ | Corroborated salt stress (strain $< -2.5\,\mu\text{m}$) | **Open RO dilution valve**, lock EC dosing |
| `PROBE_FOULING_FAULT` | Probe drift/flatline/spike while plant healthy ($F_v/F_m \ge 0.75$, $\text{CWSI} \le 0.28$) | Bio-signals healthy $\rightarrow$ probe isolated | **Inhibit EC dosing**, switch to Kalman estimate |
| `NOMINAL` | All climate, root-zone, and physiological channels aligned | Optimal growth trajectory | Maintain closed-loop PID fertigation |

- **Harvest Assimilator (`HarvestAssimilator`):** Fuses daily **GDD**, **DLI**, and **CV $\text{PSA}$** via scalar Kalman + Verhulst–Pearl growth ($A_{\max}=340\text{ cm}^2$) to output **Days-to-Harvest** & **Projected Biomass (g)**.

### Speaker Notes
> "All signals converge into our 6-regime diagnostic tree. Notice the strict safety gate on Osmotic Salinity: it can only fire if the EC probe is NOT flagged as fouled AND plant physiology confirms distress. Meanwhile, our Harvest Assimilator fuses thermal Growing Degree Days, Daily Light Integral, and camera leaf area to continuously forecast days to harvest and expected fresh biomass."

---

# PART III: IN-DEPTH RESULTS, DATASETS & JURY Q&A DEFENSE (SLIDES 12–17)

---

## Slide 12 (Q&A Defense 1): "What Data Did You Use? Is It Real or Toy Data?"
**Visual Layout:** Structured table of all **13 Open-Access Datasets** physically verified in `datasets/` + `datasets/MANIFEST.json`.

### In-Depth Evidence & Counter-Details
- **Every benchmark in `evaluation/run_experiments.py` runs against 13 real, open-access academic datasets** (no proprietary black-box data):
  1. **KOMATSUNA RGB-D** (Uchiyama et al., *ICCVW 2017*): `300` pixel-masked indoor rosette frames (`9.34 MB`).
  2. **Hydroponic Lettuce 32-Day Time-Lapse** (`ic/lettuce-dataset-1`): `32` daily frames + `sensors.tsv` (`1.78 MB`).
  3. **Lettuce-NPK Deficiency Series** (Lewis et al.): `57` hydroponic frames (`FN=12, -N=15, -P=15, -K=15`).
  4. **PlantVillage** (*arXiv:1511.08060*): `100` controlled lab leaf frames (`20` per class across 5 conditions).
  5. **PlantDoc** (Singh et al., *ACM COMPASS 2019*): `45` wild outdoor in-field frames (harsh sun/shadows).
  6. **Wageningen AGC 2022** (Wageningen Univ. / Koidra): `75,551` 5-min greenhouse climate rows + fresh weight + tipburn scores across 6 compartments (`14.43 MB`).
  7–13. **Seven Peer-Reviewed Zenodo Datasets:** Soil EC/WC (`18023932`, 240 eval ticks), Hydroponic Ion Dosing (`17794636`), Lettuce Spectra (`20394352`), Greenhouse Ventilation (`18958752`), Drought Decoupling (`15185308`), Plant Salt Biomarkers (`19386720`), and Piikkio 3D Lettuce Harvest Mass (`8410252`).

### Speaker Notes (If Judges Ask About Data Authenticity)
> "We did not evaluate on toy synthetic images. All 13 datasets are open-access academic benchmarks physically committed and checksummed in our repository—spanning 300 pixel-annotated KOMATSUNA masks, 75,551 real greenhouse rows from Wageningen AGC 2022, wild outdoor PlantDoc images, and seven peer-reviewed Zenodo telemetry datasets."

---

## Slide 13 (Q&A Defense 2): "Why No Deep Learning? Does CV Hold Up Outdoors?"
**Visual Layout:** Embed [`evaluation/figures/fig1_cv_komatsuna_growth.png`](evaluation/figures/fig1_cv_komatsuna_growth.png) + exact tables from [`exp1_cv_segmentation.csv`](evaluation/tables/exp1_cv_segmentation.csv) & [`exp2_foliar_stress.csv`](evaluation/tables/exp2_foliar_stress.csv).

### In-Depth Evidence & Counter-Details
- **Experiment 1 — KOMATSUNA Segmentation (`n = 300`) & 32-Day Growth:**
  - **ExG:** `0.8612` IoU ($\pm 0.0555$), `0.9245` Dice, `1.18 ms/frame`.
  - **ExGR:** `0.8310` IoU ($\pm 0.0785$), `0.9056` Dice, `0.67 ms/frame`.
  - **ExGR + CIELAB Fusion (PhytoTwin):** **`0.8558` IoU** ($\pm 0.0595$), **`0.9212` Dice**, **`0.9419` Precision**, **`0.9057` Recall**, **PSA $R^2 = 0.9982$** at **`1.38 ms/frame`** (sub-2 ms on CPU, zero GPU/weights).
  - **32-Day Lettuce Growth:** PSA expanded from **$1.10\text{ cm}^2$ (Day 2)** to **$76.39\text{ cm}^2$ (Day 31)**; logistic fit **$R^2 = 0.9385$** ($A_{\max}=77.92\text{ cm}^2, r=0.25\text{ day}^{-1}$).
- **Experiment 2 — Foliar Stress ROC-AUC (1,000-Sample Bootstrap 95% CI):**
  - **Lettuce Healthy vs. `-N` Chlorosis:** **`0.9597`** `[0.9028–0.9972]` (`n=12` vs `30`).
  - **Lettuce Healthy vs. `-K` Necrosis:** **`1.0000`** `[1.0000–1.0000]` *(Welch $p < 0.001$; clean studio contrast)*.
  - **PlantVillage Healthy vs. Scorch:** **`0.9750`** `[0.9200–1.0000]` (`p = 0.00148`).
  - **PlantDoc Wild Outdoor Crops:** **`0.6493`** `[0.3819–0.8646]` (`5.09%` healthy vs `7.53%` virus background noise).
- **How We Counter:** We intentionally keep **PlantDoc's 0.6493 AUC** front-and-center—it proves why pure RGB fails under harsh outdoor sunlight, justifying **biophysical sensor fusion** for field crops while proving **0.96–0.98 AUC** holds inside controlled LED growth chambers (CEA / Moon / Mars).

### Speaker Notes
> "Why not use a heavy CNN? First, on indoor CEA trays like KOMATSUNA, our vectorized ExGR + CIELAB fusion achieves 0.8558 IoU and 0.9982 area correlation in 1.38 milliseconds on a CPU—no GPU needed. Second, we tested PlantDoc wild outdoor images honestly and got 0.6493 AUC. That drop is our strongest scientific argument: single cameras fail in wild sunlight, which is precisely why PhytoTwin fuses vision with root and microclimate physics."

---

## Slide 14 (Q&A Defense 3): "How Do You Prove Kalman Stops False Alarms Without Missing Real Salinity?"
**Visual Layout:** Embed [`evaluation/figures/fig2_kalman_soft_sensor.png`](evaluation/figures/fig2_kalman_soft_sensor.png) + Experiment 3 metrics table ([`exp3_kalman_soft_sensor.csv`](evaluation/tables/exp3_kalman_soft_sensor.csv)).

### In-Depth Evidence & Counter-Details
- **Experiment 3 Protocol (Semi-Synthetic Fault Injection on Real Telemetry):**
  - **Base Stream:** `240` consecutive real agricultural EC/WC ticks from **Zenodo `10.5281/zenodo.18023932`** (`Port1_EC/WC` idx `102..342`).
  - **Injected Faults:** Gradual linear calibration ramp drift ($+0.024\text{ mS/cm}$ per tick + Gaussian noise) + frozen ADC biofouling flatline while plant bio-signals remain nominal.
- **Exact Quantitative Comparison:**
  | Benchmark Metric | Raw Sensor | EMA Baseline | PhytoTwin Kalman Soft-Sensor |
  | :--- | :---: | :---: | :---: |
  | **Tracking RMSE vs. True State** | $1.1019\text{ mS/cm}$ | $1.0050\text{ mS/cm}$ | **$0.5512\text{ mS/cm}$ (-50.0%)** |
  | **False Salinity Alarm Rate** | $54.44\%$ | $44.44\%$ | **$0.00\%$** |
  | **True Salinity Anomaly Recall** | $100.0\%$ | $100.0\%$ | **$100.0\%$** |
- **Explaining the Trust Score (`73.5%` vs `64.8%`):** Under a slow $+0.024\text{ mS/cm/tick}$ ramp, trust decays smoothly across early ticks before crossing the isolation threshold—eliminating filter chatter—and `100.0%` recall confirms real salinity (when corroborated by $F_v/F_m$ & CWSI) is never masked.

### Speaker Notes
> "To test probe drift fairly, we took 240 real soil EC ticks from Zenodo 18023932 and injected a slow +0.024 mS/cm per-tick calibration ramp plus a flatline. Raw sensors and EMA filters trigger false salinity alarms 44% to 54% of the time. PhytoTwin cuts tracking RMSE in half to 0.5512 mS/cm, achieves 0.00% false alarms, and still maintains 100% recall when true salinity stress occurs. The trust score transitions smoothly from 73.5% nominal to 64.8% faulted across the ramp rather than chattering."

---

## Slide 15 (Q&A Defense 4): "Does Calcium-Lock Happen in Real Farms? Isn't 100% Ablation Accuracy Unrealistic?"
**Visual Layout:** Embed [`evaluation/figures/fig3_agc2022_calcium_lock_ablation.png`](evaluation/figures/fig3_agc2022_calcium_lock_ablation.png) + Wageningen 6-compartment table + 600-trial noisy confusion matrix.

### In-Depth Evidence & Counter-Details
- **Real Greenhouse Proof — Wageningen AGC 2022 (`75,551` rows, 6 compartments):**
  - **`Koala`:** `12,354` rows, mean $\text{CO}_2 = 798.9\text{ ppm}$, mean $\text{VPD} = 0.554\text{ kPa}$, **High-$\text{CO}_2$ + Low-VPD Risk = $27.14\%$** $\rightarrow$ **Severe Tipburn = $4.00 / 5.0$**.
  - **`Reference`:** `12,354` rows, **Risk = $0.05\%$** $\rightarrow$ **Clean Harvest = $1.06 / 5.0$**.
  - **`CVA` Logistic Biomass Fit:** **$R^2 = 0.9938$** ($319.5\text{ g}$ final fresh weight).
- **600-Trial Noisy Boundary-Overlap Ablation (Not a 100% Toy Test!):**
  - Injected continuous Gaussian sensor noise ($\sigma_{\text{EC}}, \sigma_{\text{DO}}, \sigma_{\text{VPD}}, \sigma_{\text{CWSI}}$) + **$14\%\text{–}17\%$ boundary-overlap transitions**.
  - **Single-Sensor Baseline:** **$77.33\%$** accuracy.
  - **PhytoTwin Multimodal Engine:** **$91.83\%$ accuracy** (**Macro $F_1 = 0.9232$**).
  - **Confusion Matrix Precision:** **`0.9892–1.0000` precision** on all 5 stress/fault classes (`100/100` on `PROBE_FOULING_FAULT`; `1` drought/salinity overlap). The `48` false negatives (`17` Ca-lock, `14` hypoxia, `9` drought, `8` salinity predicted as `NOMINAL`) are mild pre-symptomatic boundary cases—intentionally prioritizing **zero false-positive pump actions**.

### Speaker Notes
> "First, Wageningen AGC 2022 proves on 75,551 real rows that high-CO2, low-VPD exposure drives severe tipburn: compartment Koala spent 27.14% of the season in that zone and scored 4.00 tipburn, versus 0.05% and 1.06 in Reference. Second, we deliberately avoided an artificial 100% synthetic score by injecting continuous sensor noise and 14–17% boundary-overlap cases into our 600-trial ablation. Single-sensor thresholds drop to 77.33%, while PhytoTwin achieves 91.83% accuracy and 0.989 to 1.000 precision across every stress class—never triggering a false-positive pump dump."

---

## Slide 16 (Q&A Defense 5): "What Happens During Blackouts & What Is Real Hardware vs. Simulated?"
**Visual Layout:** Embed [`evaluation/figures/fig4_dtn_compression_blackout.png`](evaluation/figures/fig4_dtn_compression_blackout.png) + DTN arithmetic table + Hardware Scope matrix.

### In-Depth Evidence & Counter-Details
- **Experiment 5 — DTN Wire Compression & 360s Blackout (`720` packets):**
  - **Mean Compressed Packet:** **`200.1 bytes`** (`204.0 B` max; `100% < 1 KB`) vs. `267.1 B` uncompressed JSON.
  - **Exact Bandwidth Reduction:** **$99.992\%$** — **$12,244\times$ smaller** than a $2.45\text{ MB}$ raw 720p frame ($2,450,000 \div 200.1$), and **$4,138\times$ smaller** than an $828\text{ KB}$ compressed JPEG.
  - **Zero-Loss Replay:** `360 / 360` blackout packets buffered in SQLite FIFO and replayed chronologically upon reconnect $\rightarrow$ **`0` lost packets (`720 / 720` synced)**.
- **Transparent Hardware vs. Simulation Scope:**
  - **Physical ESP32 Node ([`esp32_sensor_node.ino`](firmware/esp32_sensor_node/esp32_sensor_node.ino)):** Wires physical DHT22 (Air Temp/RH, `GPIO 4`), capacitive soil VWC (`GPIO 34`), LDR light (`GPIO 35`), and 3 closed-loop relay/PWM actuators (`GPIO 25/26/27`). (`PIN_EC_ADC` on `GPIO 32` is reserved with galvanic isolation guidance).
  - **Dataset / Biophysical Sim Channels:** Optical DO and PAM $F_v/F_m$ (expensive lab probes) are supplied by open-access dataset streams or the coupled biophysical engine, always flagged with explicit `BIOPHYSICAL SIM` / `SIM OVERRIDE` provenance badges.

### Speaker Notes
> "In Experiment 5, our zlib-compressed packets average 200.1 bytes—over 12,244 times smaller than a raw 2.45 MB 720p video frame—and replayed all 360 queued packets with zero loss after a 360-second blackout. On hardware scope, we stay 100% transparent: our ESP32 sketch reads real DHT22, soil moisture, and light sensors and actuates three relays/PWM fans, while expensive lab sensors like optical DO and PAM fluorescence are supplied by real datasets or our biophysical simulator with explicit provenance badges."

---

## Slide 17: Scientific Honesty, Verification Status & Live Demo
**Visual Layout:** 2-column wrap-up — *Left:* "Scientific Honesty & Scope Limits"; *Right:* "Verified Engineering Readiness & Live Demo Controls".

### On-Slide Bullet Points
- **Scientific Honesty & Explicit Boundaries:**
  1. **Indoor CEA vs. Weedy Fields:** `0.8558` IoU holds on indoor trays (KOMATSUNA); open muddy fields with weeds require semantic segmentation.
  2. **Kalman Soft-Sensor Role:** Designed as a **temporary fail-safe bridge** preventing fertilizer overdosing during probe fouling—not a permanent substitute for physical recalibration.
  3. **Explicit Escalation & Fail-Safe Rules:**
     - **Prolonged Probe Fault ($> 24\text{ h}$):** If `probe_trust_pct` stays below $70\%$ past 24 hours, escalate a mandatory physical recalibration/cleaning alert for crew or technicians.
     - **Camera Lens Condensation:** In high-humidity chambers, if ExGR canopy area drops precipitously within seconds while climate and root sensors remain nominal, flag optical occlusion and fall back to VPD, stem strain, and $F_v/F_m$ monitoring.
  4. **Safety-First Calibration:** Diagnostic thresholds favor **high stress precision (`0.989–1.000`)** over premature boundary alarms.
- **Headline Empirical Proof (13 Open-Access Datasets):** `0.8558` IoU (`1.38 ms` CV) · `0.00%` Kalman false salinity alarms (`0.5512` mS/cm RMSE) · `91.83%` noisy multi-stress accuracy (vs. `77.33%` baseline) · `200.1 B` DTN packets (`12,244×` smaller than raw video, `0` loss).
- **Verified Software & Live Mission Control (`100%` Offline):**
  - **Automated Testing:** `13 / 13` `pytest` unit & FastAPI/WebSocket integration tests passing; `ruff` linter clean.
  - **Live Stage Demo (`http://127.0.0.1:8000`):** Switch substrates (`Soil` / `Hydroponic`), toggle **Communication Blackout**, inject all 6 faults (`CO2 Ca-Lock`, `EC Drift`, `EC Flatline`, `Hypoxia`, `Drought`, `Salinity`), inspect `< 210 B` compressed packets, and scrub 32-day / KOMATSUNA GT feeds live.

### Speaker Notes
> "To summarize with full scientific honesty: our ExGR vision targets controlled indoor trays rather than weedy outdoor fields, our Kalman soft-sensor is a temporary maintenance bridge rather than a permanent probe replacement, and our classifier is tuned for zero false-positive pump dumps. Every module is verified with 13 passing automated tests, clean linting, and a 100% offline 4-panel Mission Control dashboard ready for live fault-injection and blackout demonstration. Thank you—we welcome your questions."
