# PhytoTwin — Master Slide-Builder Prompt & Exact 17-Slide Layout Blueprint

> **How to Use This File:** Copy everything inside the `MASTER PROMPT` block below and send it to your presentation designer (or paste it alongside `PHYTOTWIN_16_SLIDE_MASTER_DECK.md` into an AI slide builder / Claude / Gamma / PowerPoint Copilot). Every slide specifies **exact box dimensions (in inches on a `13.333" × 7.5"` 16:9 canvas)**, **exact diagrams**, **exact image embeds**, and **exact verified numbers**—with **zero cost/pricing figures**.

---

## MASTER PROMPT (Copy-Paste Ready)

```text
ROLE & GOAL:
You are an expert scientific & technical presentation designer building the final PowerPoint (.pptx) deck for "PhytoTwin" at Soil-Thon 2026 (Theme: "Remote Monitoring of Plant Growth: Sensor-Based and Advanced Technologies", Event: Thursday 3 Dec, 10:00 AM, Room PRP516, strict 5-minute pitch + Q&A).

CANVAS & GLOBAL DESIGN SYSTEM (STRICTLY ENFORCE ON ALL 17 SLIDES):
- Slide Size: Widescreen 16:9 (13.333" wide × 7.500" high).
- Safe Margins: 0.55" left/right, 0.45" top/bottom (usable content area = 12.233" × 6.600").
- Color Palette (Clean Dark-Slate Scientific + Agronomic Emerald):
  - Background: Deep Slate #0B1220 (or crisp Light Off-White #F8FAFC for print/bright projector; keep high contrast >= 7:1). Using Dark Mode (#0B1220) with Card Fill (#131D31) and Border (1 pt #263552) matches our live Mission Control UI.
  - Primary Accent (Healthy / PhytoTwin): Emerald #10B981
  - Secondary Accent (Data / Physics / DTN): Cyan #22D3EE
  - Warning / Chlorosis / Boundary Alert: Amber #F59E0B
  - Critical / Fault / Traditional Failure: Rose #F43F5E
  - Primary Text: #F1F5F9 | Muted Secondary Text: #94A3B8
- Typography:
  - Font Family: Inter or Segoe UI (clean sans-serif); Consolas / JetBrains Mono for telemetry tags & numbers.
  - Slide Header Title: 24–26 pt Bold (1 line max, inside top bar).
  - Subtitle / Takeaway Bar: 13–14 pt Regular (#94A3B8 or #22D3EE).
  - Card / Box Titles: 15–16 pt Bold.
  - Body Bullets & Table Cells: 12–13.5 pt Regular (NEVER smaller than 11 pt anywhere).
  - KPI Big Numbers: 26–32 pt Bold.
- Top Header Zone (Every Slide, y = 0.35" to 1.25", full width 12.23"):
  - Left (w = 9.5"): Slide Title + 1-line Subtitle.
  - Right (w = 2.6"): Top-right Pill Badge (e.g., "STAGE 1/8 · 0:25" in Emerald, or "APPENDIX · Q&A" in Cyan) + small "Back to Main" / "Jump to Appendix" hyperlink button on Appendix slides.
- Footer Zone (Every Slide, y = 7.05" to 7.35", 9.5 pt #64748B):
  - Left: "PhytoTwin · Remote Monitoring of Plant Growth · Soil-Thon 2026"
  - Right: Slide Number + Quick Jump Links (if Main Stage) or "↩ Return to Slide 17" (if Appendix).

DECK ORDER & HYPERLINK STRUCTURE (17 SLIDES TOTAL):
- PART A — MAIN STAGE DECK (Slides 1–8 in deck order, 4m 30s total):
  1. [Deck Slide 1]  Title, Theme & Space/CEA Mission Hook (0:25)
  2. [Deck Slide 2]  The 4 Fatal Flaws of Current Farm IoT (0:35)
  3. [Deck Slide 3]  The Identical Symptom Trap + Space Boundary-Layer Physics (0:35)
  4. [Deck Slide 4]  Industry Benchmark: PhytoTwin vs. Traditional Methods (0:35)
  5. [Deck Slide 5]  Two-Loop Delay-Tolerant Architecture (200.1 B DTN) (0:35)
  6. [Deck Slide 6]  Edge Computer Vision (1.38 ms) & 0.45 R_max Radial Zoning (0:30)
  7. [Deck Slide 7]  Biophysical Coupling & "Plant-as-Sensor" Kalman Soft-Sensor (0:30)
  8. [Deck Slide 8]  Headline Results, Fail-Safes & 45-Sec Live Demo (1:05)
- PART B — HYPERLINKED Q&A APPENDIX (Slides 9–17 in deck order, jumped to on demand):
  9.  [Appendix A1] What Are We Truly Monitoring? (3 Dimensions vs. Destructive Sampling)
  10. [Appendix A2] State of the Art: 3 Tiers of Agricultural Sensing
  11. [Appendix A3] Full Hardware/Software Stack, Provenance Badges & Power Budget (< 2.5 W / < 10 W) [NO COST/PRICE!]
  12. [Appendix A4] 6-Regime Multimodal Diagnostic Matrix & Harvest Assimilator
  13. [Appendix A5] Complete 13 Open-Access Datasets Portfolio
  14. [Appendix A6] Exp 1 & Exp 2 Results: KOMATSUNA CV, 32-Day Growth & PlantDoc Wild AUC (embed fig1)
  15. [Appendix A7] Exp 3 Results: Kalman Soft-Sensor Under Probe Drift on Zenodo 18023932 (embed fig2)
  16. [Appendix A8] Exp 4 Results: Wageningen AGC 2022 Tipburn & 600-Trial Noisy Ablation (embed fig3)
  17. [Appendix A9] Exp 5 Results: 200.1 B DTN Compression, 360s Blackout & Hardware Scope (embed fig4)

DO NOT INCLUDE ANY COST, RUPEE (₹), OR PRICING FIGURES ANYWHERE IN THE DECK.

================================================================================
DETAILED SLIDE-BY-SLIDE BUILDER SPECIFICATIONS
================================================================================

--- DECK SLIDE 1 (STAGE 1/8 · 0:25): Title, Theme & Mission Hook ---
- Header:
  - Title: "PhytoTwin: Edge-to-Remote Plant Growth Digital Twin"
  - Subtitle: "Remote Monitoring of Plant Growth: Sensor-Based & Advanced Technologies | Soil-Thon 2026"
  - Pill Badge: "STAGE 1/8 · 0:25"
- Layout (2-Column Asymmetric Split + Bottom Banner, y = 1.40" to 6.85"):
  - Left Card (x = 0.55", y = 1.40", w = 6.30", h = 4.35", Dark Card w/ Emerald left accent border 4 pt):
    - Heading (16 pt Bold Emerald): "Pre-Symptomatic Crop Intelligence"
    - 4 concise bullets (13 pt):
      1. "The Core Problem: Visible yellowing & wilting appear AFTER irreversible yield loss."
      2. "Earth CEA & Space Habitats: Sealed lunar/Martian chambers run at 1,000–4,000 ppm CO2 (vs. ~420 ppm Earth) and 0.16g–0.38g reduced gravity that suppresses convective airflow."
      3. "Our Solution: A 1 Hz offline Edge Digital Twin fusing computer vision, FAO-56 biophysics & self-healing soft-sensing."
      4. "Zero-Loss Sync: Compresses full plant health into 200.1-byte delay-tolerant packets."
  - Right Visual Box (x = 7.05", y = 1.40", w = 5.73", h = 4.35", rounded card):
    - Insert high-res screenshot of the PhytoTwin 4-Panel Mission Control UI (http://127.0.0.1:8000) OR a clean vector diagram showing an overhead RGB camera + ESP32 node above a leafy rosette feeding 3 glowing pill layers: [1 Hz Edge CV] -> [Physics + Kalman] -> [200.1 B DTN].
  - Bottom Full-Width Tagline Banner (x = 0.55", y = 5.95", w = 12.23", h = 0.85", fill #132A2E, border #10B981):
    - Centered 15 pt Bold text: "Moving Agriculture from Reactive Crisis Management to Pre-Symptomatic Physiology"

--- DECK SLIDE 2 (STAGE 2/8 · 0:35): The 4 Fatal Flaws of Existing Farm IoT ---
- Header:
  - Title: "Why Existing Farm IoT Fails: 4 Critical Blind Spots"
  - Subtitle: "Sensors alone do not prevent crop death when biology, chemistry, lighting, or networks fail"
  - Pill Badge: "STAGE 2/8 · 0:35"
- Layout (2×2 Grid of Equal Cards, y = 1.45" to 6.85"):
  - Grid dimensions: Top row y = 1.45", Bottom row y = 4.20"; Left col x = 0.55", Right col x = 6.80"; Each card: w = 5.98", h = 2.55".
  - Card 1 (Top-Left, Rose accent): "1. The 48-Hour Silent Damage Window"
    - Mini horizontal 4-step timeline graphic inside card: [DO Drops] -> [ATP/Aquaporins Stall] -> [Transpiration Halts] -> [Wilting Visible].
    - Big callout: "Up to 40% permanent biomass loss BEFORE leaves look yellow."
  - Card 2 (Top-Right, Amber accent): "2. Chemical Blindness of Bulk EC"
    - Mini dual-beaker graphic: Tank A (NO3- + K+, EC = 2.0) vs. Tank B (Toxic Na+ + Cl-, EC = 2.0).
    - Bullet: "Standard EC meters read identical 2.0 mS/cm—blind to toxic salt buildup."
  - Card 3 (Bottom-Left, Rose accent): "3. Electrochemical Biofouling & Drift"
    - Mini probe-tip illustration showing biofilm scale + upward drifting arrow.
    - Bullet: "Submerged EC/pH probes foul, drift, or flatline—tricking PID controllers into toxic fertilizer overdosing."
  - Card 4 (Bottom-Right, Cyan accent): "4. Bandwidth Blackouts & Lighting Fragility"
    - Bullet 1: "720p raw video (~2.45 MB/frame) fails on rural links and 4–24 min Mars blackouts."
    - Bullet 2: "Pure RGB vision degrades sharply under harsh, erratic outdoor sunlight."

--- DECK SLIDE 3 (STAGE 3/8 · 0:35): The Identical Symptom Trap + Space Physics ---
- Header:
  - Title: "The Identical Symptom Trap: Opposite Causes, Identical Wilting"
  - Subtitle: "Why single-sensor thresholds trigger catastrophic mis-dosing"
  - Pill Badge: "STAGE 3/8 · 0:35"
- Layout (Top Central Symptom Box -> 4 Branching Cause Cards + Bottom Space Callout):
  - Top Center Hub Box (x = 3.65", y = 1.40", w = 6.00", h = 0.85", fill #2D1622, border #F43F5E):
    - 15 pt Bold: "OBSERVED SYMPTOM: Wilting, Stomatal Closure & Leaf Burn"
  - 4 Downward Arrows pointing to 4 Vertical Cards (y = 2.55", h = 3.15", w = 2.90" each; x = 0.55", 3.66", 6.77", 9.88"):
    - Card 1 (Cyan): "Root Hypoxia" | Trigger: "DO < 3.5 mg/L or VWC > 80%" | Mechanism: "Roots suffocate; aquaporins shut" | Fix (Green badge): "Halt irrigation; max aeration"
    - Card 2 (Amber): "Osmotic Salinity" | Trigger: "True EC > 2.8 mS/cm" | Mechanism: "Reverse osmotic pull" | Fix: "Flush RO water; lock dosing"
    - Card 3 (Rose): "High-CO2 Calcium Lock" | Trigger: "CO2 > 1200 ppm + VPD < 0.45 kPa" | Mechanism: "Zero transpiration stalls Ca2+ to inner young leaves (normal EC!)" | Fix: "Boost airflow & dehumidify; NO fertilizer"
    - Card 4 (Purple/Slate): "Substrate Drought" | Trigger: "VWC < 25%, strain < -4 um" | Mechanism: "True soil water deficit" | Fix: "15s targeted fertigation pulse"
  - Bottom Full-Width Callout Strip (x = 0.55", y = 5.88", w = 12.23", h = 0.95", fill #10203A, border #22D3EE):
    - 12.5 pt Bold Cyan + White: "Space-Habitat Boundary-Layer Physics: Sealed spacecraft/planetary chambers run at 1,000–4,000 ppm CO2 (vs. ~420 ppm Earth), while 0.16g (Moon) and 0.38g (Mars) suppress buoyancy convection—thickening leaf boundary layers and worsening Ca2+ lock (mirroring Wageningen Koala: 27.14% risk -> 4.00 severe tipburn)."

--- DECK SLIDE 4 (STAGE 4/8 · 0:35): Industry Benchmark — PhytoTwin vs. Traditional Methods ---
- Header:
  - Title: "Industry Benchmark: PhytoTwin vs. Traditional Methods"
  - Subtitle: "Closing the gaps across sensing speed, probe faults, multi-stress accuracy, and blackout survival"
  - Pill Badge: "STAGE 4/8 · 0:35"
- Layout (1 Full-Width Styled Comparison Table, x = 0.55", y = 1.45", w = 12.23", h = 5.30"):
  - 6 Columns (Widths: Metric 2.23", Manual Lab 1.85", Threshold PLC 1.95", Cloud+Video 1.95", Pure CNN AI 1.95", PhytoTwin 2.30" highlighted with Emerald border & #0F2924 tint).
  - 6 Rows (Header + 5 Comparison Rows, row height ~0.88"):
    - Row 1 (Monitoring & Speed): Destructive; 24–48 h lag | 1D EC/VWC rules; blind | High cloud latency | Vision-only; needs GPU | **1 Hz offline edge (1.38 ms CPU CV)**
    - Row 2 (Probe Biofouling): N/A (manual) | Fails: 54.4% false alarms | Passes corrupted values | Blind to root chemistry | **Kalman soft-sensor (0.00% false alarms)**
    - Row 3 (Multi-Stress Accuracy): Post-mortem only | Fails: 77.3% accuracy | Manual inspection | Fails in wild light (0.649 AUC) | **91.83% acc (0.989–1.000 stress prec)**
    - Row 4 (Blackout & Bandwidth): Manual logs | No telemetry history | Breaks offline; 2.45 MB raw | Heavy upload | **200.1 B zlib (12,244x smaller); 0 loss**
    - Row 5 (Space / Remote Fit): Consumes crop & crew | Unsafe w/o calibration | Fails 4–24 min Mars delay | Brittle w/o physics | **Built for CEA, farms & Lunar/Mars**

--- DECK SLIDE 5 (STAGE 5/8 · 0:35): Two-Loop Delay-Tolerant Architecture ---
- Header:
  - Title: "Two-Loop Edge-to-Remote Architecture (Blackout Immune)"
  - Subtitle: "Separating 1 Hz autonomous plant survival from < 1 KB delay-tolerant remote telemetry"
  - Pill Badge: "STAGE 5/8 · 0:35"
- Layout (2 Large Side-by-Side Loop Containers + Bottom Packet Strip, y = 1.45" to 6.85"):
  - Left Container — Loop 1 (x = 0.55", y = 1.45", w = 6.20", h = 4.30", Emerald border):
    - Title: "LOOP 1: Fast Local Edge Loop (1 Hz · 100% Offline)"
    - Draw 4-step vertical/grid flowchart inside:
      [Probes & Camera (ESP32 + RGB / Sim)] -> [ExGR+CIELAB CV + Penman-Monteith Physics] -> [6-Regime Classifier + Kalman Soft-Sensor] -> [Local SQLite WAL (edge_store.db) + Safe Actuator Dispatch]
    - Tag: "Runs uninterrupted during total internet or Mars-to-Earth blackouts"
  - Center Connector Arrow (x = 6.80", y = 3.30", w = 0.45"): "JSON State"
  - Right Container — Loop 2 (x = 7.30", y = 1.45", w = 5.48", h = 4.30", Cyan border):
    - Title: "LOOP 2: Slow Delay-Tolerant Sync (No Raw Video!)"
    - Draw branching flowchart inside:
      [Compact JSON Snapshot] -> [zlib Level-9 + Base64 (200.1 B mean)] -> Diamond Decision: {Link Online?}
      - YES -> [Transmit Synced Packet]
      - NO -> [Buffer in SQLite FIFO Queue] --(On Reconnect)--> [Chronological FIFO Replay]
  - Bottom KPI Strip (x = 0.55", y = 5.95", w = 12.23", h = 0.90", 3 equal KPI cards):
    - KPI 1: "200.1 B Mean Wire Packet (100% < 1 KB)"
    - KPI 2: "12,244x Bandwidth Reduction vs. 2.45 MB Raw 720p"
    - KPI 3: "0 Packets Lost Across 360s Blackout Replay"

--- DECK SLIDE 6 (STAGE 6/8 · 0:30): Edge Computer Vision & Spatial Leaf Zoning ---
- Header:
  - Title: "Zero-GPU Edge Vision & Nutrient Mobility Radial Zoning"
  - Subtitle: "Sub-2 ms canopy phenotyping grounded in plant vascular transport physics"
  - Pill Badge: "STAGE 6/8 · 0:30"
- Layout (Left Pipeline + Equation Card, Right Radial Zoning Diagram, y = 1.45" to 6.85"):
  - Left Card (x = 0.55", y = 1.45", w = 6.10", h = 5.35"):
    - Section 1 (h = 2.45"): "1. Vectorized ExGR + CIELAB Segmentation (1.38 ms CPU)"
      - Formula box (Consolas): ExGR = 3g - 2.4r - b  +  CIELAB a*/b* hole-filling
      - Metrics: "Extracts Projected Shoot Area (PSA cm2) & Compactness without GPU weights"
      - Benchmark pill: "0.8558 IoU · 0.9212 Dice · 0.9982 PSA R^2 (KOMATSUNA n=300)"
    - Section 2 (h = 2.65"): "2. Nutrient Mobility Theory -> 0.45 R_max Geometry"
      - Bullet 1 (Amber): "Outer Perimeter (d >= 0.45 R_max, Mature Leaves): Mobile nutrients (N, P, K, Mg) translocate to shoots -> outer chlorosis/necrosis."
      - Bullet 2 (Rose): "Inner Core (d < 0.45 R_max, Young Meristem): Immobile nutrients (Ca2+, B) travel only in xylem sap -> inner tipburn."
  - Right Visual Diagram Box (x = 6.85", y = 1.45", w = 5.93", h = 5.35"):
    - Draw a clean top-down plant rosette schematic (or embed a real Raw + Overlay pair from PhytoTwin) showing:
      - Green external contour + white centroid cross (x_bar, y_bar)
      - Dashed Yellow Ring at r = 0.45 * R_max
      - Label inside ring: "Inner Core (d < 0.45 R_max) -> Ca2+ Tipburn"
      - Label outside ring: "Outer Perimeter (d >= 0.45 R_max) -> N/K/Salinity"
      - Color legend: Amber = Chlorosis (b* > 15), Crimson = Necrosis (L* < 38).

--- DECK SLIDE 7 (STAGE 7/8 · 0:30): Biophysical Coupling & Kalman Soft-Sensor ---
- Header:
  - Title: "Biophysical Coupling & 'Plant-as-Sensor' Kalman Soft-Sensor"
  - Subtitle: "Using the plant's own physiology to catch drifting or biofouled root probes"
  - Pill Badge: "STAGE 7/8 · 0:30"
- Layout (Top Physics Strip -> Middle Signal-Gating Diagram -> Bottom Proof Strip, y = 1.45" to 6.85"):
  - Top Strip (x = 0.55", y = 1.45", w = 12.23", h = 1.15", 4 mini cards):
    - "VPD (Magnus-Tetens)" | "ET0 (FAO-56 Penman-Monteith)" | "CWSI (Idso Canopy Delta-T)" | "Michaelis-Menten Kinetics"
  - Middle Diagram (x = 0.55", y = 2.80", w = 12.23", h = 2.75", split into 3 connected blocks):
    - Block A (w = 3.5"): "Raw Probe Stream (EC / pH)" -> checks 10-tick variance (< 0.002 flatline), monotonic drift (> 0.30), step spike (> 0.45), bounds.
    - Block B (w = 3.8", Emerald border): "Biological Truth Gate: plant_healthy = (Fv/Fm >= 0.75) AND (CWSI <= 0.28) AND (strain >= -4.0 um)"
    - Block C (w = 4.1", Cyan border): "1D Adaptive Kalman Filter: If anomaly AND plant_healthy -> R_eff = 10,000 (K -> 0), isolate probe, drop trust %, inhibit dosing!"
  - Bottom Proof Strip (x = 0.55", y = 5.75", w = 12.23", h = 1.10", 3 KPI cards):
    - "0.5512 mS/cm RMSE (vs. 1.1019 Raw, -50%)" | "0.00% False Salinity Alarms (vs. 54.44% Raw)" | "100.0% True Salinity Recall"

--- DECK SLIDE 8 (STAGE 8/8 · 1:05): Results Snapshot, Fail-Safes & 45-Sec Live Demo ---
- Header:
  - Title: "Verified Performance, Safety Fail-Safes & Live Mission Control"
  - Subtitle: "13 open-access datasets · Explicit operational boundaries · 100% offline live demo"
  - Pill Badge: "STAGE 8/8 · 1:05 (incl. 0:45 Demo)"
- Layout (Top 4-KPI Bar + Bottom 2-Column Split, y = 1.45" to 6.85"):
  - Top KPI Strip (y = 1.45", h = 1.25", 4 cards x w = 2.91"):
    - Card 1: "0.8558 IoU" | "1.38 ms CV · R^2 = 0.9385 (32d)"
    - Card 2: "0.00% False Alarms" | "Zenodo 18023932 Kalman Drift"
    - Card 3: "91.83% Accuracy" | "600-Trial Noisy Ablation (vs. 77.3%)"
    - Card 4: "200.1 B / Packet" | "12,244x vs. Raw Video · 0 Loss"
  - Bottom-Left Card (x = 0.55", y = 2.90", w = 6.10", h = 3.95"):
    - Title: "Scientific Honesty & Explicit Fail-Safe Rules"
    - Bullet 1: "Indoor vs. Weedy Fields: ExGR targets indoor CEA trays; open muddy fields need semantic segmentation (PlantDoc wild AUC = 0.6493 proves fusion need)."
    - Bullet 2: "Prolonged Probe Fault (> 24 h): If probe_trust_pct < 70% past 24h, escalate mandatory technician/crew recalibration alert."
    - Bullet 3: "Camera Lens Condensation: Sudden ExGR area drop while climate/root sensors remain nominal flags optical occlusion & falls back to VPD, strain & Fv/Fm."
    - Bullet 4: "Zero-False-Alarm Tuning: 0.989–1.000 stress precision; 13/13 pytest passing, ruff clean."
  - Bottom-Right Card (x = 6.85", y = 2.90", w = 5.93", h = 3.95", Emerald border):
    - Title: "45-Second Live Demo Flow (http://127.0.0.1:8000)"
    - Numbered 4-click stage script:
      1. "Inject CO2 Ca-Lock -> Inner stress spikes, VPD drops, dosing HELD."
      2. "Inject EC Drift -> Raw EC climbs, Kalman holds steady, Trust drops, 0 false alarms."
      3. "Toggle Blackout -> Packets queue in SQLite FIFO; restore link -> 0-loss replay."
      4. "Inspect 200 B zlib packet + 32-day / KOMATSUNA GT feeds."
    - Bottom Hyperlink Buttons: "[Jump to Appendix: Datasets | fig1 | fig2 | fig3 | fig4]"

================================================================================
HYPERLINKED Q&A APPENDIX (SLIDES 9–17) — INCLUDE "↩ Return to Slide 8" BUTTON
================================================================================

--- SLIDE 9 (APPENDIX A1): What Are We Truly Monitoring? ---
- Left Box (w = 5.2"): Destructive Sampling (leaf cutting, 48h oven drying, no continuous feedback) vs. Non-Invasive Continuous Monitoring.
- Right Box (w = 6.8", 3 stacked horizontal bars):
  1. Morphological: PSA (cm2), compactness, growth velocity.
  2. Physiological: Stomatal conductance, transpiration T_r, CWSI, Fv/Fm.
  3. Root-Zone: VWC, DO, EC, pH, ion uptake.

--- SLIDE 10 (APPENDIX A2): 3 Tiers of Agricultural Sensing ---
- 3 Equal Vertical Columns (w = 3.9" each, y = 1.50" to 6.40"):
  - Col 1: Root-Zone (VWC, EC, pH, DO, Root Temp) -> "Availability"
  - Col 2: Microclimate (VPD, PPFD, DLI, Air Temp/RH, CO2) -> "Evaporative Pull"
  - Col 3: Proximal Plant-as-Sensor (CWSI, Fv/Fm, Stem Strain, Top-Down CV) -> "Biological Response"

--- SLIDE 11 (APPENDIX A3): Hardware/Software Stack, Provenance & Power Budget ---
- Top Box (w = 12.23", h = 2.8"): 3-layer stack diagram:
  - Hardware: Overhead RGB Camera + Optional ESP32 USB-Serial (`esp32_sensor_node.ino`: DHT22 GPIO4, VWC GPIO34, LDR GPIO35, 3-ch Valve/Fan/AirPump GPIO25/26/27) + Coupled Biophysical Simulator (`app/telemetry.py`).
  - Provenance Badges (4 colored pills): [USB ESP32] [CV LIVE / DATASET] [BIOPHYSICAL SIM] [SIM OVERRIDE].
  - Software: FastAPI + WebSocket, OpenCV/NumPy, SQLite WAL, zlib L9, Zero-CDN Chart.js.
- Bottom Box (w = 12.23", h = 2.3", NO COST/PRICE!):
  - "Edge Compute & Power Budget: ESP32 Sensor-Actuator Node < 2.5 W per rack | Edge Compute Gateway (RPi 4/5 or compact x86 running 1.38 ms CPU CV, zero GPU, zero cloud dependency) < 10 W."

--- SLIDE 12 (APPENDIX A4): 6-Regime Multimodal Diagnostic Matrix & Harvest ETA ---
- Top Table (w = 12.23", h = 4.2", 4 cols x 7 rows): Full 6-regime matrix (`HIGH_CO2_CALCIUM_LOCK`, `ROOT_HYPOXIA`, `SUBSTRATE_DROUGHT`, `OSMOTIC_SALINITY`, `PROBE_FOULING_FAULT`, `NOMINAL`) with exact triggers, spatial/bio signals, and actuator actions.
- Bottom Strip (w = 12.23", h = 1.0"): "HarvestAssimilator: Fuses GDD + DLI + CV PSA via Verhulst-Pearl Kalman filter (A_max = 340 cm2) -> live Days-to-Harvest & Projected Biomass (g)."

--- SLIDE 13 (APPENDIX A5): Complete 13 Open-Access Datasets Portfolio ---
- Clean 5-Row Grouped Table (w = 12.23", h = 5.3", Cols: Domain | Datasets & Citations | Scale | Exact Validation Role):
  1. Canopy Segmentation & Growth: KOMATSUNA RGB-D (ICCVW 2017, 300 masks) + Hydroponic Lettuce 32-Day (`ic/lettuce-dataset-1`, 32 frames + `sensors.tsv`) -> Exp 1 IoU, 1.38 ms latency, R^2 = 0.9385 logistic fit.
  2. Controlled Foliar Stress: Lettuce-NPK (Lewis et al., 57 frames FN/-N/-P/-K) + PlantVillage (arXiv:1511.08060, 100 frames) -> Exp 2 ROC-AUC (0.9597–1.0000).
  3. Wild In-Field Stress: PlantDoc (Singh et al., ACM COMPASS 2019, 45 wild outdoor frames) -> Exp 2 boundary test (0.6493 AUC proves RGB alone fails outdoors).
  4. Greenhouse Climate & Tipburn: Wageningen AGC 2022 (Wageningen/Koidra, 75,551 rows across 6 compartments + harvest tipburn/weight) -> Exp 4 Ca-lock risk & biomass R^2 = 0.9938.
  5. Root, Ion & Bio-Telemetry: 7 Zenodo Datasets (`18023932` 240 EC/WC ticks, `17794636`, `20394352`, `18958752`, `15185308`, `19386720`, `8410252`) -> Exp 3 Kalman drift test + Michaelis-Menten & drought physics calibration.

--- SLIDE 14 (APPENDIX A6): Exp 1 & 2 — CV Segmentation, Growth & Foliar Stress ---
- Left Image Box (x = 0.55", y = 1.45", w = 7.10", h = 5.35"): EMBED `evaluation/figures/fig1_cv_komatsuna_growth.png`
- Right Metrics Card (x = 7.85", y = 1.45", w = 4.93", h = 5.35"):
  - Exp 1 (KOMATSUNA n=300): ExGR+CIELAB = 0.8558 IoU (±0.0595), 0.9212 Dice, 0.9419 Prec, 0.9057 Rec, PSA R^2=0.9982, 1.38 ms/frame.
  - Exp 1 (32-Day Lettuce): PSA 1.10 -> 76.39 cm2, Logistic R^2 = 0.9385.
  - Exp 2 (1,000-Bootstrap 95% CI ROC-AUC):
    - Lettuce -N Chlorosis: 0.9597 [0.9028–0.9972]
    - Lettuce -K Necrosis: 1.0000 [1.0000–1.0000] (studio contrast)
    - PlantVillage Scorch: 0.9750 [0.9200–1.0000]
    - PlantDoc Wild Outdoor: 0.6493 [0.3819–0.8646] (proves sensor fusion need!)

--- SLIDE 15 (APPENDIX A7): Exp 3 — Adaptive Kalman Soft-Sensor on Zenodo 18023932 ---
- Left Image Box (x = 0.55", y = 1.45", w = 7.10", h = 5.35"): EMBED `evaluation/figures/fig2_kalman_soft_sensor.png`
- Right Table + Notes Card (x = 7.85", y = 1.45", w = 4.93", h = 5.35"):
  - Protocol: 240 real ticks (`Port1_EC/WC` idx 102..342) + gradual +0.024 mS/cm/tick ramp + frozen flatline.
  - Table (Raw | EMA | PhytoTwin Kalman):
    - RMSE: 1.1019 | 1.0050 | **0.5512 mS/cm (-50.0%)**
    - False Salinity Alarms: 54.44% | 44.44% | **0.00%**
    - True Salinity Recall: 100.0% | 100.0% | **100.0%**
  - Trust Dynamics Note: Smooth decay from 73.5% (nominal) -> 64.8% (faulted) across early ramp before isolation gate, preventing filter chatter.

--- SLIDE 16 (APPENDIX A8): Exp 4 — Wageningen AGC 2022 & 600-Trial Noisy Ablation ---
- Left Image Box (x = 0.55", y = 1.45", w = 7.10", h = 5.35"): EMBED `evaluation/figures/fig3_agc2022_calcium_lock_ablation.png`
- Right Evidence Card (x = 7.85", y = 1.45", w = 4.93", h = 5.35"):
  - Wageningen AGC 2022 (75,551 rows, 6 compartments):
    - Koala: 27.14% high-CO2/low-VPD risk -> **4.00/5.0 severe tipburn**
    - Reference: 0.05% risk -> **1.06/5.0 clean**
    - CVA Biomass Logistic Fit: **R^2 = 0.9938** (319.5 g)
  - 600-Trial Noisy Ablation (Gaussian noise + 14–17% boundary overlap):
    - Single-Sensor Baseline: **77.33%** accuracy
    - PhytoTwin Multimodal: **91.83% accuracy (0.9232 Macro F1)**, **0.989–1.000 stress precision**, 100/100 fouling detection; conservative false negatives prioritize zero false-positive pump dumps.

--- SLIDE 17 (APPENDIX A9): Exp 5 — DTN Compression, 360s Blackout & Hardware Scope ---
- Left Image Box (x = 0.55", y = 1.45", w = 7.10", h = 5.35"): EMBED `evaluation/figures/fig4_dtn_compression_blackout.png`
- Right Evidence Card (x = 7.85", y = 1.45", w = 4.93", h = 5.35"):
  - Exp 5 (720 AGC-derived packets, 360s blackout):
    - Compressed Size: **200.1 B mean** (204.0 B max; 100% < 1 KB) vs. 267.1 B raw JSON
    - Bandwidth Reduction: **99.992%** (**12,244x** smaller than 2.45 MB raw 720p; **4,138x** smaller than 828 KB JPEG)
    - Blackout Recovery: **360/360** queued -> **0 lost packets (720/720 synced)**
  - Hardware vs. Simulation Scope:
    - Physical ESP32 (`esp32_sensor_node.ino`): DHT22 (GPIO4), VWC (GPIO34), LDR (GPIO35) + 3 relay/PWM actuators (GPIO25/26/27); EC GPIO32 reserved w/ galvanic isolation note.
    - Lab Channels (DO, Fv/Fm): Supplied via real dataset streams / biophysical simulator with explicit provenance badges.
```
