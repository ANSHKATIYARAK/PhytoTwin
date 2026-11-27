# PhytoTwin Open-Access Research Benchmark Datasets

All datasets indexed in `datasets/MANIFEST.json` are open-access academic corpora retrieved reproducibly via [`scripts/fetch_datasets.py`](../scripts/fetch_datasets.py) under explicit permissive licenses (`MIT`, `CC-BY-4.0`, `CC-BY-SA-4.0`, or public academic release).

| Folder | Source / Citation | License / DOI | Modality & PhytoTwin Role |
| :--- | :--- | :--- | :--- |
| `agc2022_lettuce/` | Wageningen UR & Koidra AGC 2022 (`koidra/GH_Lettuce`) | MIT | 6 independent greenhouse lettuce compartments: 5-min microclimate (`Tair`, `Rhair`, `CO2air`, `PARin`, `Tleaf_ridder`, `stomata_cond`, `Transp_ridder`), weekly `PlantWeight.csv`, and harvest **`Tip-burn`** labels. |
| `komatsuna_rgbd/` | Uchiyama et al., IEEE ICCVW 2017 (`limu.ait.kyushu-u.ac.jp/~agri/komatsuna/`) | Academic Release | 300 indoor *Komatsuna* RGB plant growth images + 300 human-labeled ground-truth pixel segmentation masks (`rgbd_plant` & `rgbd_label`) for CV IoU/Dice/PSA validation. |
| `lettuce_timelapse_32d/` | Hydroponic Salad Greens (`ic/lettuce-dataset-1`) | CC-BY-SA-4.0 | 32-day overhead hydroponic lettuce daily growth time-lapse frames + `sensors.tsv` water/air temperature log. |
| `lettuce_npk/` | Hydroponic Lettuce NPK (`ethanclewis/Lettuce-NPK`) | Open GitHub Release | Real hydroponic lettuce RGB images across Full Nutrient (`FN`), `-N` chlorosis, `-P`, and `-K` marginal tip/edge necrosis. |
| `foliar_stress_rgb/` | PlantVillage (`spMohanty/PlantVillage-Dataset`) & PlantDoc (`pratikkayal/PlantDoc-Dataset`) | CC0 / CC-BY-4.0 | Curated clean-background and wild-background foliar disease/scorch/chlorosis subsets testing CV segmentation robustness across illumination & soil clutter. |
| `zenodo_17794636_hydroponic_dosing/` | *Temporal variation of nutrient ratios within hydroponic nutrient solutions* | CC-BY-4.0 / `10.5281/zenodo.17794636` | Real hydroponic EC/pH/nutrient dosing dynamics. |
| `zenodo_18023932_soil_ec_salt/` | *Soil moisture, electrical conductivity, and soil temperature under salt inputs* | CC-BY-4.0 / `10.5281/zenodo.18023932` | Multi-sensor soil VWC, EC, and soil temperature time-series with genuine salinity intrusion pulses for Kalman soft-sensor benchmarking. |
| `zenodo_18958752_greenhouse_window/` | *AgriDataValue — Automatic Greenhouse Window Opening* | CC-BY-4.0 / `10.5281/zenodo.18958752` | Real greenhouse IoT climate & ventilation actuation telemetry. |
| `zenodo_20394352_lettuce_spectra/` | *Optimising Spectral Composition in Hydroponic Lettuce* | CC-BY-4.0 / `10.5281/zenodo.20394352` | Hydroponic lettuce growth/biomass metrics across spectral light treatments. |
| `zenodo_15185308_drought/` | *The Multidimensionality of Plant Drought Stress* | CC-BY-4.0 / `10.5281/zenodo.15185308` | Edaphic vs. atmospheric drought response measurements. |
| `zenodo_19386720_plant_biomarker_salt/` | *Implantable Plant Biomarker Sensor for Acid & Salt Stress* | CC-BY-4.0 / `10.5281/zenodo.19386720` | In-vivo plant bio-sensor traces under abiotic salt & acid stress. |
| `zenodo_8410252_piikkio_mass/` | *Piikkio2023 Lettuce Fresh Weight Reference* | `10.5281/zenodo.8410252` | Reference lettuce fresh/dry biomass ground truth. |

To re-fetch and re-index all datasets from scratch:
```bash
python scripts/fetch_datasets.py
```
