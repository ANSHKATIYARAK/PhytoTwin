# Research & Techniques Dossier: Remote Monitoring of Plant Growth (IoT + Agriculture)

> **Scope:** Independent, domain-grounded synthesis of existing peer-reviewed research, technical architectures, agricultural sensing physics, computer-vision phenotyping, closed-loop control, open-source tooling, and public datasets for **Remote Monitoring of Plant Growth: Sensor-based and advanced technologies for monitoring plant growth**.
>
> **Sources Synthesized:** Multi-source literature and web retrieval across **OpenAlex** (175 unique scholarly works queried across *Smart Agriculture and AI* `T10616`, *Remote Sensing in Agriculture* `T10111`, and *Engineering and Agricultural Innovations* `T12710`), **Europe PMC** (24 open-access abstracts plus 4 full-text 2023–2026 review papers), **arXiv** preprints (indexed via OpenAlex), and web technical documentation.

---

## 1. Unified 4-Layer Architecture (IoT + Plant Science Bridge)

Across recent IEEE, *Sensors*, *Computers and Electronics in Agriculture*, and *Frontiers in Plant Science* surveys, modern remote plant monitoring systems converge on a **Cloud–Edge–Device Collaborative Architecture** organized into four functional tiers (`PMC12558850`, `PMC8434609`, `10.1109/access.2019.2932609`):

```text
[1. Perception Layer]        Soil/Solution Probes (VWC, EC, pH, ISE, DO) + Microclimate (T, RH, PAR, CO2)
                             + Plant Bio-Sensors (Thermal CWSI, Fluorescence, Sap Flow, Dendrometers, EIS, Wearables)
                             + Imaging (RGB, RGB-D, Multispectral/Hyperspectral, LiDAR)
                                    │
                                    ▼ (LoRaWAN / SX1280 FLRC / Zigbee / NB-IoT / Wi-Fi / BLE)
[2. Edge / Fog Layer]        ESP32 / STM32 / Raspberry Pi / Jetson Gateways
                             • Local signal filtering, sensor fusion, TinyML / quantized CNN-ViT inference
                             • Low-latency closed-loop actuation (PID / Fuzzy / MPC irrigation, dosing, LEDs)
                                    │
                                    ▼ (MQTT / CoAP / OGC SensorThings / FIWARE NGSI-LD / 5G)
[3. Cloud / Twin Layer]      Time-series DB (InfluxDB) + ThingsBoard / FIWARE Context Broker
                             • Process-based crop models (WOFOST, DSSAT, AquaCrop) + EnKF data assimilation
                             • Multi-season ML/LSTM forecasting, Federated Learning, Digital Twin simulations
                                    │
                                    ▼
[4. Application Layer]       Grafana / Web / Mobile Dashboards, Automated Alerts, VRT & CEA Actuation
```

### Architectural Topologies (`PMC12558850`)
1. **Hierarchical (Perception → Processing → Decision):** Most widely deployed; raw sensing stays on end nodes, fast thresholding/CV filtering runs on edge gateways, and long-horizon forecasting runs in the cloud.
2. **Star-like (Cloud-Centric):** Useful for coordinated UAV/UGV fleets or multi-site cloud orchestration where bandwidth is reliable.
3. **Chain / Relay:** Data hops sequentially across edge relays; tailored for remote or obstructed terrain where direct backhaul is weak.
- **Measured Impact in Literature:** Hybrid Edge–Fog–Cloud task scheduling (e.g., MILP optimization across large node deployments cited in `PMC12558850`) reduced energy consumption by **36%**, carbon emissions by **43%**, and network congestion by **86%**, while edge-cloud stream processing for pest/crop imaging cut transmission latency by **~40%**.

---

## 2. Pillar A: Agricultural & Plant-Science Sensing Techniques

### 2.1 Root-Zone Hydrology & Soil/Solution Nutrient Sensing (`PMC11768686`, `PMC13802166`)
Traditional grab-sampling and lab assays fail to capture spatial heterogeneity and temporal uptake spikes (e.g., `PMC11768686` notes a **48-hour iron deficiency** in hydroponic spinach caused a **40% final yield reduction** even after correction, whereas maintaining nutrients within **±10%** of target boosted tomato yield by **25%**).

| Parameter | Sensing Principles & Hardware | Key Agronomic Insight & Limitations |
| :--- | :--- | :--- |
| **Volumetric Water Content (VWC)** | **Capacitive / Frequency Domain Reflectometry (FDR)** and **Time Domain Reflectometry (TDR)** (dielectric permittivity of soil matrix); resistive probes (prone to electrolysis/corrosion) | Distinguishes plant-available capillary water from gravitational drainage and unavailable hygroscopic water; accuracy drifts with clay content, temperature, and salinity (`PMC11768686`). |
| **Electrical Conductivity (EC)** | AC-excited conductive/inductive electrodes (e.g., maintaining **1.8–2.2 mS/cm** in hydroponic lettuce, `PMC11768686`) | Proxies total dissolved ionic salts and osmotic potential; **cannot distinguish individual ions** (`PMC13802166` — two solutions with identical EC can have completely different $\text{NO}_3^-$/$\text{K}^+$/$\text{Ca}^{2+}$ ratios). Moderate EC elevation can act as *eustress* improving tomato soluble solids, while excessive EC causes osmotic distress. |
| **pH ("Master Variable")** | Glass electrochemical probes, **ISFET** (Ion-Sensitive Field-Effect Transistors) | Governs nutrient speciation and solubility (optimal **5.5–6.5** in hydroponics). High pH precipitates P, Fe, Mn, Zn, Cu causing chlorosis; pH drift also signals plant uptake imbalance (nitrate uptake alkalinizes rhizosphere; ammonium uptake acidifies it, `PMC13802166`). |
| **Specific Macronutrients (N, P, K, Ca)** | **Ion-Selective Electrodes (ISEs)** ($\text{NO}_3^-$, $\text{K}^+$, $\text{PO}_4^{3-}$, $\text{Ca}^{2+}$), **NIR/MIR diffuse reflectance spectroscopy**, **Laser-Induced Breakdown Spectroscopy (LIBS)** | ISEs achieved **±0.02 mg/L** nitrogen detection accuracy in automated field systems (`PMC11768686`, improving NUE by 20% and yield by 15%); **LIBS** reached **6–13% relative error** in hydroponic solution nutrients (`PMC11768686`). ISEs require frequent recalibration and suffer interference/fouling in heterogeneous soils. |
| **Dissolved Oxygen (DO) & Flow Rate** | Optical luminescence / polarographic DO sensors; inline flow meters | Keeping DO **> 6 mg/L (ppm)** reduces root disease (*Pythium*) by **15%** and increases leafy green biomass by **18%** (`PMC11768686`). Flow rate governs root boundary-layer thickness, oxygen renewal, and mechanosensing (`MCA`/`MSL`/`OSCA` channels, `PMC13802166`). |
| **Broad Soil Properties** | **Electromagnetic Induction (EMI)**, **Ground Penetrating Radar (GPR)**, penetrometers, UAV/satellite **SAVI / TSAVI / NDSI** spectral indices | Maps compaction, salinity, soil organic matter, and sparse-canopy background variation (`PMC11768686`). |

### 2.2 Microclimate, Energy Balance & Systems-Dynamics Coupling (`PMC13802166`)
Modern Controlled-Environment Agriculture (CEA) research (`PMC13802166`) stresses that single-factor setpoints fail because light, $\text{CO}_2$, VPD, and fertigation converge on **three coupled plant feedback loops**:
1. **Carbon–Nitrogen–Phosphate Loop:** Increasing PPFD or $\text{CO}_2$ without matching $\text{NO}_3^-$ and $\text{PO}_4^{3-}$ uptake causes leaf starch accumulation and photosynthetic downregulation; mobile shoot-to-root `HY5` signaling links light perception to root `NRT2.1` nitrate uptake.
2. **Hydraulic–Mineral Loop:** High light/$\text{CO}_2$ accelerates leaf expansion while elevated $\text{CO}_2$ reduces stomatal conductance—starving low-transpiring young leaves or fruits of xylem-immobile **Calcium (Ca)** and **Boron (B)** (causing lettuce tipburn or tomato blossom-end rot even when tank EC looks normal).
3. **Architecture–Sink Loop:** Photoreceptors (**phytochromes**, **cryptochromes**, **phototropins**, **UVR8**) interpret Blue (400–500 nm), Red (640–700 nm), and Far-Red ratios as developmental information—altering compactness, branching, and fruit sink demand.

Core atmospheric & water-balance equations used across precision agriculture:
- **Vapor Pressure Deficit (VPD):** Difference between saturation vapor pressure at leaf/air temperature and actual vapor pressure; directly drives transpiration rate and stomatal aperture.
- **FAO-56 Penman-Monteith Evapotranspiration ($ET_0$):** Gold-standard reference evapotranspiration computed from solar radiation, air temperature, humidity, and wind speed, scaled by crop coefficient ($K_c$) and stress coefficient ($K_s$) to estimate crop water demand.
- **Daily Light Integral (DLI):** Integrated PPFD ($\mu\text{mol}\cdot\text{m}^{-2}\cdot\text{s}^{-1}$) over a 24-hour photoperiod ($\text{mol}\cdot\text{m}^{-2}\cdot\text{d}^{-1}$).
- **Growing Degree Days (GDD):** Accumulated thermal units above a crop base temperature to track phenological stages.

### 2.3 Non-Invasive Plant Physiological & Wearable Bio-Sensors ("Plant-as-Sensor")
Rather than inferring plant stress solely from soil or air, proximal physiological sensors treat the plant itself as the biosensor:

1. **Thermal Infrared & CWSI (Crop Water Stress Index):**
   - When roots face water or osmotic deficit, stomata close, halting evaporative cooling and raising canopy temperature ($T_{\text{canopy}}$) above ambient air ($T_{\text{air}}$). Normalizing $(T_{\text{canopy}} - T_{\text{air}})$ against fully transpiring (wet) and non-transpiring (dry) baselines produces a **0–1 CWSI stress score** before visible wilting occurs.
2. **Chlorophyll Fluorescence ($F_v/F_m$, SIF):**
   - Measures light re-emitted at **650–850 nm** by chlorophyll during photosynthesis (e.g., Photosystem II efficiency via PAM fluorometry or Solar-Induced Fluorescence). Detects drought, heat, nutrient, or herbicide stress **pre-symptomatically**; greenhouse trials cited in `PMC13802166` used fluorescence feedback every **15 minutes** to dynamically modulate lighting.
3. **Sap Flow & Stem/Fruit Dendrometers:**
   - **Sap Flow:** Thermal dissipation (Granier) or heat-pulse probes track xylem water flux in real time.
   - **LVDT / Strain Dendrometers:** Measure micrometer-scale stem/fruit expansion and contraction, deriving **Maximum Daily Shrinkage (MDS)** and **Daily Growth (DG)** to schedule irrigation from direct plant turgor dynamics.
4. **Leaf Wetness Sensors (LWS):**
   - Dielectric/impedance leaf mimics track surface dew/moisture duration to trigger fungal disease risk alerts (e.g., powdery mildew).
5. **Electrical Impedance Spectroscopy (EIS) & EIT (`PMC13807668` 2026 Review):**
   - Applies small-signal AC across frequencies to measure complex impedance $Z = Z_{\text{re}} + i Z_{\text{im}}$ and phase angle ($\phi$): low frequencies reflect extracellular/apoplastic resistance ($R_e$), while higher frequencies penetrate capacitive cell membranes ($C_m$) to reflect intracellular fluid resistance ($R_i$), commonly modeled via Cole-Cole / Constant Phase Elements ($Z_{\text{CPE}} = 1 / [Q(i\omega)^\alpha]$) or Double-Shell circuits (using tools like `DearEIS`).
   - Captures sub-minute stomatal/light kinetics, dehydration, salinity, chilling, and hypoxia—**but** `PMC13807668` highlights critical caveats: low-frequency electrode polarization (EP) artifacts, non-uniqueness of equivalent circuits, and **overlap across stresses** (drought, salinity, anoxia, and heavy-metal injury can shift resistance/capacitance similarly without cross-stress ML validation).
6. **Flexible Wearable & In-Vivo Plant Bioelectronics (`PMC11602912`, `10.34133/plantphenomics.0051`, `10.3389/fpls.2024.1406074`, `10.1002/advs.202414748`, `10.1007/s11119-023-10049-1`, `10.3390/s26196241`):**
   - **Leaf/Stem Tattoos & Hydrogels:** Stretchable rGO, polymer, and biodegradable hydrogel patches monitor micro-strain growth, stomatal micro-humidity, temperature gradients, and stress VOCs (salicylic/jasmonic acid, pathogen volatiles)—including self-powered DC energy-harvesting hydrogels (`PMC11602912`).
   - **Bioristor (In-Vivo OECT):** An Organic Electrochemical Transistor implanted directly in tomato stems continuously measured sap ion/water dynamics in field conditions to optimize irrigation (`10.1007/s11119-023-10049-1`).
   - *Key Biological Caveat (`10.1021/acssensors.5c02510`):* Many lab wearable sensors are not tested across realistic crop canopies or growth stages and overlook stomatal gas-exchange interference or attachment drift as leaves expand.

### 2.4 Optical, Spectral & 3D Computer-Vision Phenotyping (`PMC11768470`, `10.1016/j.molp.2020.01.008`, `10.3390/rs15020354`)
- **RGB Vegetation Indices & Morphometrics:**
  - **Excess Green Index ($\text{ExG} = 2G - R - B$)** and **ExG–ExR** cleanly isolate green canopy from soil/pot backgrounds using low-cost RGB cameras.
  - Extracts **Projected Shoot/Canopy Area (PCA)**, height, bounding perimeter, compactness, leaf count, and RGB/HSV/Lab color shifts (chlorosis yellowing, necrosis browning) over time.
- **Multispectral & Hyperspectral Indices:**
  - **NDVI** $(NIR - Red)/(NIR + Red)$, **SAVI/TSAVI** (soil-adjusted for early-stage canopies), **GNDVI**, **NDRE** (red-edge chlorophyll sensitivity), plus full hyperspectral reflectance cubes for biochemical pigment and pre-visual pathogen/nutrient detection.
- **3D Structural Phenotyping:**
  - **LiDAR**, **RGB-D depth cameras** (structured light / ToF), and multi-view photogrammetry reconstruct 3D point clouds to quantify canopy volume, Leaf Area Index (LAI), stem diameter, internode length, and leaf angle distribution—often processed with PointNet/3D-CNN segmentation and fused with thermal/hyperspectral layers.

---

## 3. Pillar B: IoT Engineering, Edge AI & Control Techniques

### 3.1 Wireless Protocols & Telemetry Stack Comparison
Real-world agricultural IoT splits into a **Physical/Radio Layer** and an **Application/Interoperability Layer** (`10.1109/jiot.2024.3486369`, `PMC10459062`, `PMC12558850`, `PMC13693079`):

| Technology / Protocol | Layer & Spectrum | Typical Range & Rate | Power & Topology | Best Agricultural Use Case & Caveats |
| :--- | :--- | :--- | :--- | :--- |
| **LoRa / LoRaWAN** | LPWAN (Sub-GHz ISM: 868/915 MHz) | **2–15+ km** (rural); 0.3–50 kbps | Very low power (multi-year battery); star-of-stars to private gateway | Large open-field soil/weather grids (`10.1109/jiot.2024.3486369`); **cannot** stream high-rate continuous telemetry or camera frames due to duty-cycle & bandwidth limits. |
| **OpenFLRC (SX1280)** | 2.4 GHz FLRC (`PMC13693079`, 2026) | Point-to-point continuous telemetry; **115,200 bps** | Dedicated carrier board w/ low-ESR transient decoupling | Overcomes sub-GHz LoRa duty-cycle and bitrate bottlenecks for continuous high-rate scientific sensor telemetry. |
| **NB-IoT** | Cellular LPWAN (Licensed LTE, 180 kHz) | **1–10+ km** (tower-dependent); ~26–127 kbps | Low–moderate power (PSM/eDRX); cellular star | Distributed farms with cellular coverage and zero gateway setup; recurring SIM/carrier cost and dead zones in valleys. |
| **Zigbee (802.15.4)** | WPAN (2.4 GHz) | **10–100 m** per hop; 250 kbps | Very low power; **self-healing mesh** | High-density greenhouses, grow racks, and multi-valve irrigation clusters where nodes relay packets. |
| **Wi-Fi / BLE / 5G** | WLAN / WPAN / WWAN | Local (Wi-Fi/BLE) to regional (5G) | Higher power (Wi-Fi/5G); high bandwidth | ESP32-CAM / RGB / thermal imaging streams, greenhouse local hubs, and UAV–machinery 5G edge links (`PMC12558850`). |
| **MQTT & CoAP** | Application Messaging | Transport-agnostic | Minimal packet overhead; pub/sub broker (MQTT) or REST-like UDP (CoAP) | De-facto telemetry standard from ESP32/STM32/gateways to ThingsBoard, InfluxDB, or Mycodo. |
| **OGC SensorThings / FIWARE (NGSI-LD) / SAREF** | Interoperability & Semantic Standards | HTTP/MQTT | Standardized spatial/entity context brokers | Solves multi-vendor agricultural device silos (`PMC12558850`, `PMC10459062`); treats crops, sensors, and zones as semantic digital entities. |

### 3.2 Edge Hardware, Energy Autonomy & Electronics Design
- **Field & Canopy Nodes:** **STM32** (ultra-low-power deep-sleep cycles for long-life soil/NPK/EC nodes) and **ESP32 / ESP32-CAM** (Wi-Fi/BLE, local PWM/PID dosing, and edge camera snapshots). Critical hardware requirement in hydroponics: **galvanic/analog signal isolation** between submerged pH and EC probes to prevent ground-loop interference.
- **Edge Compute Gateways:** **Raspberry Pi** (Mycodo/PlantCV/MQTT broker/InfluxDB) and **NVIDIA Jetson Nano/Orin** (real-time multi-camera YOLO/CNN inference).
- **Energy Autonomy:** Solar + Li-ion nodes (e.g., `PMC13587726` **TOTEM** open-source solar-powered vertical aeroponics, 2026), event-driven/thresholded radio wakeups, and emerging self-powered hydrogel harvesters (`PMC11602912`).

### 3.3 Edge AI, Computer Vision & Multimodal ML
- **TinyML & Model Compression (`10.1109/access.2023.3294111`, `PMC12558850`):** Pruning, INT8 quantization, depthwise separable convolutions (MobileNetV2/V3, EfficientNet-Lite), and knowledge distillation run via **TensorFlow Lite Micro / TFLite**, **PyTorch Mobile**, and **ONNX Runtime** on MCUs and ARM gateways (e.g., Dong et al. 2024 cited in `PMC12558850` achieved **89% pest/disease recognition accuracy** over LoRaWAN while slashing cloud image traffic).
- **Modern Vision & Phenotyping Models:**
  - **YOLOv8 / YOLOv11 / YOLOv12 & RF-DETR (DINOv2 + deformable attention):** Instance segmentation and real-time fruit/leaf/disease detection in complex foliage (`10.1016/j.compag.2024.109090`, `10.1016/j.aiia.2024.07.001`, `arXiv:2504.13099`).
  - **MobilePlantViT (`arXiv:2503.16628`):** Mobile-friendly hybrid Vision Transformer for generalized plant disease classification.
  - **Few-Shot Learning (`PMC8897954`) & Zero-Shot Synthetic Annotation (`arXiv:2411.11285`):** Tackles agricultural labeled-data scarcity via metric learning, augmentation, and LLM/VLM-assisted dataset generation.
- **Time-Series Forecasting, Survival Analysis & Multimodal Fusion:**
  - Hybrid **EMD + GRU / LSTM** for nonlinear greenhouse climate prediction (`PMC7085784`), **Random Forest / SVM** sensor-fusion models (`PMC11768686`), **Rek-Surv** (`PMC13196313`, 2026) lightweight deep survival modeling for predicting *when* plant infectious disease will emerge, and **Federated Learning (FL)** + Differential Privacy so multiple farms train shared models without exposing raw farm telemetry (`PMC12558850`).

### 3.4 Closed-Loop Control, Crop Process Models & Digital Twins
- **Control Progression (`PMC12558850`, `PMC11768686`):**
  1. **Rule/Threshold Automation:** Simple soil moisture or VPD hysteresis relays (fast to implement, prone to oscillation).
  2. **PID Control (w/ Intermittent PWM Dosing):** Essential for hydroponic pH/EC peristaltic dosing—pulses small doses (e.g., 2s on, 30s mixing wait) to prevent overshoots during fluid mixing lags.
  3. **Fuzzy Logic Control (FLC):** Encodes expert agronomic heuristics across non-linear multi-input rules (e.g., moisture + solar radiation + VPD -> irrigation duration, `PMC12558850`).
  4. **Model Predictive Control (MPC) & Multi-Agent RL (MARL):** Optimizes multi-variable trade-offs (maximizing photosynthesis while minimizing LED/HVAC energy costs over weather horizons).
- **Process-Based Crop Models + Data Assimilation (`arXiv:2504.16141`, `10.3390/horticulturae12020139`, `10.1016/j.ecolmodel.2026.111764`):**
  - Classical mechanistic engines—**WOFOST**, **DSSAT** (40+ crops, C/N/water balance), **AquaCrop** (FAO water-driven productivity), and **APSIM**—are coupled with real-time IoT ground probes, UAV multispectral maps, and **Sentinel-2** (10–20 m, ~5-day revisit) LAI/NDVI via **Ensemble Kalman Filters (EnKF)** or hybrid **Process-Based + Deep Learning** architectures (`arXiv:2504.16141`).
- **Digital Twins (DT) & Cognitive Digital Twins (`PMC10459062`, `PMC12558850`):**
  - True DTs require **bidirectional synchronization** (physical farm/greenhouse → virtual state estimation → "what-if" simulation → automated actuation commands back to physical relays/valves), evolving toward semantic/ontology-grounded **Cognitive Twins**.

---

## 4. Pillar C: Open-Source Stacks & Public Datasets (Ready to Deploy)

### Open-Source Software & Hardware Ecosystems
- **[PlantCV](https://plantcv.danforthcenter.org/):** Python computer-vision library (Danforth Plant Science Center) specifically for plant image segmentation, projected shoot area, shape morphometrics, color/chlorophyll histograms, and batch time-series phenotyping.
- **[Mycodo](https://github.com/kizniche/Mycodo):** Open-source Python/Raspberry Pi environmental monitoring and PID regulation system with native MQTT/REST inputs, time-series graphing, and relay actuation.
- **[ThingsBoard](https://thingsboard.io/) / [FIWARE](https://www.fiware.org/) / InfluxDB + Grafana:** Production-ready telemetry ingestion, rule-engine alerts, NGSI-LD context brokering, and high-frequency time-series dashboards.
- **Open-Source Research Hardware (`HardwareX` 2026):** **OpenFLRC v1.0** (`PMC13693079`, SX1280 2.4 GHz 115.2 kbps telemetry board) and **TOTEM** (`PMC13587726`, solar-powered modular vertical aeroponics).
- **EIS Fitting:** **DearEIS** (`PMC13807668`) for Kramers–Kronig validation and weighted complex nonlinear least-squares circuit fitting.

### Benchmark Public Datasets
| Dataset | Primary Task | Environment & Modalities | Access / Format |
| :--- | :--- | :--- | :--- |
| **PlantVillage** | Disease Classification (38 classes, 14 crops) | 54,000+ controlled lab RGB leaf images | GitHub (`spMohanty/PlantVillage-Dataset`), HuggingFace, TFDS, Kaggle |
| **PlantDoc** | Disease Detection & Localization (27 classes, 13 species) | 2,500+ unconstrained real-world images w/ bounding boxes | GitHub (`pratikkayal/PlantDoc-Dataset`), Roboflow (COCO/YOLO) |
| **KOMATSUNA** | 3D Growth Tracking & Leaf Segmentation | Indoor *Komatsuna* multi-view RGB + RGB-D depth + pixel masks | Kyushu Univ. (`limu.ait.kyushu-u.ac.jp/~agri/komatsuna/`), Dataset Ninja |
| **CVPPP** | Leaf Counting (LCC) & Instance Segmentation (LSC) | Controlled rosette (*Arabidopsis*, tobacco) w/ pixel masks | `plant-phenotyping.org` |

---

## 5. Cross-Cutting Research Gaps & Engineering Pitfalls (Key Talking Points)

1. **Sensor Drift, Bio-Fouling & Calibration Burden:** Submerged pH/ISE probes and buried soil probes drift quickly under salinity, bio-fouling, and temperature swings—requiring temperature compensation, signal isolation, and self-calibration ML (`PMC11768686`).
2. **Single-Metric Blindness:** Bulk EC cannot distinguish nutrient ion imbalances (`PMC13802166`); NDVI lags behind physiological onset compared to CWSI or chlorophyll fluorescence; and raw RGB classifiers trained on clean lab backgrounds (PlantVillage) degrade sharply under variable field/greenhouse lighting without background segmentation (`ExG`) or wild datasets (`PlantDoc`).
3. **Cross-Stress Signal Overlap:** As highlighted in `PMC13807668` (EIS) and `PMC13802166` (CEA), drought, salinity, hypoxia, and nutrient deficiencies produce overlapping symptoms unless physiological signals are **fused with root-zone + microclimate context** and validated across independent plants/batches (never splitting repeated frames of the same plant across train/test!).
4. **Cloud Dependency vs. Field Latency:** Relying solely on cloud servers wastes bandwidth for raw video and breaks local irrigation/climate safety during rural outages—driving the shift to **Edge AI + local PID/Fuzzy loops + asynchronous MQTT/LoRaWAN sync** (`PMC12558850`).

---

## 6. Verified Literature & Source Registry

### Europe PMC Open-Access Full-Text & Abstracts (`https://europepmc.org/`)
- **Cloud–Edge–Device Collaborative Computing in Smart Agriculture** (2025, *Frontiers in Plant Science*, 12 cites) — https://europepmc.org/article/PMC/PMC12558850 | DOI: `10.3389/fpls.2025.1668545`
- **Trends of Soil and Solution Nutrient Sensing for Open Field and Hydroponic Cultivation** (2025, *Sensors*, 14 cites) — https://europepmc.org/article/PMC/PMC11768686 | DOI: `10.3390/s25020453`
- **Electrical Impedance Spectroscopy Update on Abiotic Stress Responses in Plants** (2026) — https://europepmc.org/article/PMC/PMC13807668
- **From Setpoints to System Dynamics: Integrating Light, CO2 and Fertigation in CEA** (2026) — https://europepmc.org/article/PMC/PMC13802166
- **Enhancing Smart Agriculture by Implementing Digital Twins: A Comprehensive Review** (2023, *Sensors*, 18 cites) — https://europepmc.org/article/PMC/PMC10459062 | DOI: `10.3390/s23167128`
- **A Review of CNN Applications in Smart Agriculture Using Multimodal Data** (2025, *Sensors*, 23 cites) — https://europepmc.org/article/PMC/PMC11768470 | DOI: `10.3390/s25020472`
- **Multi-Scale Remote-Sensing Phenomics Integrated with Multi-Omics** (2025, *Plants*, 14 cites) — https://europepmc.org/article/PMC/PMC12473644 | DOI: `10.3390/plants14182829`
- **A Multifunctional Hydrogel with Multimodal Self-Powered Sensing for Outdoor Plant Monitoring** (2024, *Nano-Micro Letters*, 13 cites) — https://europepmc.org/article/PMC/PMC11602912 | DOI: `10.1007/s40820-024-01587-y`
- **Open-source SX1280 2.4 GHz FLRC transceiver (OpenFLRC v1.0)** (2026, *HardwareX*) — https://europepmc.org/article/PMC/PMC13693079 | DOI: `10.1016/j.ohx.2026.e00848`
- **TOTEM: A low-cost solar-powered aeroponic system for vertical agriculture** (2026, *HardwareX*) — https://europepmc.org/article/PMC/PMC13587726 | DOI: `10.1016/j.ohx.2026.e00838`
- **Rek-Surv: A lightweight deep survival model for plant infectious disease onset prediction** (2026) — https://europepmc.org/article/PMC/PMC13196313 | DOI: `10.1016/j.idm.2026.03.001`
- **Recent Advancements and Challenges of AIoT Application in Smart Agriculture** (2023, *Sensors*, 16 cites) — https://europepmc.org/article/PMC/PMC10098529 | DOI: `10.3390/s23073752`
- **A survey of few-shot learning in smart agriculture** (2022, *Plant Methods*, 32 cites) — https://europepmc.org/article/PMC/PMC8897954 | DOI: `10.1186/s13007-022-00866-2`
- **A Systematic Survey on Cloud, Fog, and Edge Computing in Smart Agriculture** (2021, *Sensors*, 19 cites) — https://europepmc.org/article/PMC/PMC8434609 | DOI: `10.3390/s21175922`
- **Hybrid Deep Learning Predictor for Smart Agriculture Sensing (EMD + GRU)** (2020, *Sensors*, 20 cites) — https://europepmc.org/article/PMC/PMC7085784 | DOI: `10.3390/s20051334`
- **An Energy Efficient and Secure IoT-Based WSN Framework: Application to Smart Agriculture** (2020, *Sensors*, 33 cites) — https://europepmc.org/article/PMC/PMC7180437 | DOI: `10.3390/s20072081`
- **Hydroponic Solutions for Soilless Production Systems: Smart Agriculture Perspective** (2019, *Frontiers in Plant Science*, 71 cites) — https://europepmc.org/article/PMC/PMC6668597 | DOI: `10.3389/fpls.2019.00923`

### OpenAlex Peer-Reviewed Engineering, IoT & Plant-Science Literature (`https://openalex.org/`)
- **Deep learning in agriculture: A survey** (2018, *Comput. Electron. Agric.*, 7161 cites) — https://doi.org/10.1016/j.compag.2018.02.016
- **Remote sensing for agricultural applications: A meta-review** (2019, *Remote Sens. Environ.*, 2302 cites) — https://doi.org/10.1016/j.rse.2019.111402
- **Internet-of-Things (IoT)-Based Smart Agriculture: Toward Making the Fields Talk** (2019, *IEEE Access*, 1771 cites) — https://doi.org/10.1109/access.2019.2932609
- **Machine Learning Applications for Precision Agriculture: A Comprehensive Review** (2020, *IEEE Access*, 1473 cites) — https://doi.org/10.1109/access.2020.3048415
- **From Smart Farming towards Agriculture 5.0: A Review on Crop Data Management** (2020, *Agronomy*, 1380 cites) — https://doi.org/10.3390/agronomy10020207
- **Crop Phenomics and High-Throughput Phenotyping: Past Decades, Current Challenges, and Future Perspectives** (2020, *Molecular Plant*, 1148 cites) — https://doi.org/10.1016/j.molp.2020.01.008
- **IoT-Based Smart Irrigation Systems: Overview on Recent Trends on Sensors and IoT Systems** (2020, *Sensors*, 1020 cites) — https://doi.org/10.3390/s20041042
- **Advances in greenhouse automation and controlled environment agriculture: transition to plant factories** (2018, *IJABE*, 860 cites) — https://doi.org/10.25165/j.ijabe.20181101.3210
- **Smart Farming: Internet of Things (IoT)-Based Sustainable Agriculture** (2022, *Agriculture*, 1150 cites) — https://doi.org/10.3390/agriculture12101745
- **The Path to Smart Farming: Innovations and Opportunities in Precision Agriculture** (2023, *Agriculture*, 1085 cites) — https://doi.org/10.3390/agriculture13081593
- **Deep learning and computer vision in plant disease detection: comprehensive review** (2025, *Artif. Intell. Rev.*, 807 cites) — https://doi.org/10.1007/s10462-024-11100-x
- **Smart Sensors and Smart Data for Precision Agriculture: A Review** (2024, *Sensors*, 660 cites) — https://doi.org/10.3390/s24082647
- **Agricultural object detection with YOLO: bibliometric and systematic review** (2024, *Comput. Electron. Agric.*, 570 cites) — https://doi.org/10.1016/j.compag.2024.109090
- **A Comprehensive Survey on TinyML** (2023, *IEEE Access*, 513 cites) — https://doi.org/10.1109/access.2023.3294111
- **Integration of smart sensors and IoT in precision agriculture: trends, challenges and future prospectives** (2025, *Frontiers in Plant Science*, 495 cites) — https://doi.org/10.3389/fpls.2025.1587869
- **Transformative Technologies in Digital Agriculture: IoT, Remote Sensing, and AI** (2024, *JSAN*, 401 cites) — https://doi.org/10.3390/jsan13040039
- **Remote Sensing in Field Crop Monitoring: Sensor Systems, Data Analyses and Recent Advances** (2023, *Remote Sensing*, 396 cites) — https://doi.org/10.3390/rs15020354
- **Comparing YOLOv8 and Mask R-CNN for instance segmentation in complex orchard environments** (2024, *AI in Agriculture*, 372 cites) — https://doi.org/10.1016/j.aiia.2024.07.001
- **Applying IoT Sensors and Big Data to Improve Precision Crop Production: A Review** (2023, *Agronomy*, 271 cites) — https://doi.org/10.3390/agronomy13102603
- **Advancement of Remote Sensing for Soil Measurements and Applications** (2023, *Sustainability*, 267 cites) — https://doi.org/10.3390/su152115444
- **Internet of Things Approaches for Monitoring and Control of Smart Greenhouses in Industry 4.0** (2022, *Energies*, 195 cites) — https://doi.org/10.3390/en15103834
- **LoRa Communication for Agriculture 4.0: Opportunities, Challenges, and Future Directions** (2024, *IEEE IoT J.*, 191 cites) — https://doi.org/10.1109/jiot.2024.3486369
- **IoT-Based Automated Solutions Utilizing ML for Smart and Real-Time Irrigation Management** (2024, *Sensors*, 160 cites) — https://doi.org/10.3390/s24237480
- **IoT-Based Smart Precision Farming in Soilless Agriculture** (2025, *IEEE Access*, 151 cites) — https://doi.org/10.1109/access.2025.3540317
- **WSNs for Precision Agriculture: A Review of NPK Sensor Implementations** (2023, *Sensors*, 139 cites) — https://doi.org/10.3390/s24010051
- **A Review of Environmental Control Strategies and Models for Modern Agricultural Greenhouses** (2025, *Sensors*, 97 cites) — https://doi.org/10.3390/s25051388
- **Intelligent Environmental Control in Plant Factories: Sensors, Automation, and AI** (2025, *Food Energy Secur.*, 84 cites) — https://doi.org/10.1002/fes3.70026
- **Recent Methods for Evaluating Crop Water Stress Using AI Techniques** (2024, *Sensors*, 75 cites) — https://doi.org/10.3390/s24196313
- **Wearable Sensor: An Emerging Data Collection Tool for Plant Phenotyping** (2023, *Plant Phenomics*, 72 cites) — https://doi.org/10.34133/plantphenomics.0051
- **Flexible wearable sensors for crop monitoring: a review** (2024, *Frontiers in Plant Science*, 71 cites) — https://doi.org/10.3389/fpls.2024.1406074
- **Wearable Standalone Sensing Systems for Smart Agriculture** (2025, *Advanced Science*, 51 cites) — https://doi.org/10.1002/advs.202414748
- **Sensing Technologies for Outdoor/Indoor Farming** (2024, *Biosensors*, 34 cites) — https://doi.org/10.3390/bios14120629
- **In vivo sensing to monitor tomato plants in field conditions (Bioristor OECT)** (2023, *Precision Agriculture*, 28 cites) — https://doi.org/10.1007/s11119-023-10049-1
- **Let’s Get Real: Are Wearable Plant Sensors Ready for Crop Monitoring?** (2025, *ACS Sensors*, 13 cites) — https://doi.org/10.1021/acssensors.5c02510
- **ML-integrated plant biosensors for precision agriculture: systematic review** (2026, *Sens. Actuators Rep.*) — https://doi.org/10.1016/j.snr.2026.100502
- **Next-generation plant-wearable sensors: materials, sensing mechanisms, and plant health monitoring** (2026, *Micro Nano Syst. Lett.*) — https://doi.org/10.1186/s40486-026-00275-3
- **Plant Wearable Sensors for Data-Driven Precision Agriculture** (2026, *Sensors*) — https://doi.org/10.3390/s26196241
- **Growth Simulation Model and Intelligent Management System of Horticultural Crops** (2026, *Horticulturae*) — https://doi.org/10.3390/horticulturae12020139
- **Evolution of crop models: Modeling approaches and software development** (2026, *Ecol. Model.*) — https://doi.org/10.1016/j.ecolmodel.2026.111764
- **Digital Twins for Cropping Systems: Integrating Crop Models, IoT Sensors, and AI** (2026, *IJRAR*) — https://doi.org/10.56975/ijrar.v13i4.341878

### arXiv Preprints (Retrieved via OpenAlex Index)
- **RF-DETR Object Detection vs YOLOv12 for Greenfruit Detection** (2025) — https://arxiv.org/pdf/2504.13099 | DOI: `10.48550/arxiv.2504.13099`
- **Artificial Intelligence in Sustainable Vertical Farming** (2023) — https://arxiv.org/pdf/2312.00030 | DOI: `10.48550/arxiv.2312.00030`
- **MobilePlantViT: A Mobile-friendly Hybrid ViT for Generalized Plant Disease Image Classification** (2025) — https://arxiv.org/pdf/2503.16628 | DOI: `10.48550/arxiv.2503.16628`
- **Recent applications of ML, remote sensing, and IoT approaches in yield prediction** (2023) — https://arxiv.org/pdf/2306.04566 | DOI: `10.48550/arxiv.2306.04566`
- **Deep Learning Meets Process-Based Models: A Hybrid Approach to Agricultural Challenges** (2025) — https://arxiv.org/pdf/2504.16141 | DOI: `10.48550/arxiv.2504.16141`
- **Information Fusion in Smart Agriculture: ML Applications and Future Research Directions** (2024) — https://arxiv.org/pdf/2405.17465 | DOI: `10.48550/arxiv.2405.17465`
- **Zero-Shot Automatic Annotation and Instance Segmentation using LLM-Generated Datasets** (2024) — https://arxiv.org/pdf/2411.11285 | DOI: `10.48550/arxiv.2411.11285`
- **GPT-4 as an Agronomist Assistant? Answering Agriculture Exams Using LLMs** (2023) — https://arxiv.org/pdf/2310.06225 | DOI: `10.48550/arxiv.2310.06225`
