# Downloaded Papers & Full-Text Corpus

- **arXiv PDFs (`papers/arxiv/`):** 10 verified PDFs
- **OpenAlex Open-Access PDFs (`papers/openalex/`):** 10 verified PDFs
- **Europe PMC Full-Text Articles (`papers/fulltext_txt/`):** 16 plain-text XML-extracted full papers
- **Synthesis Report:** [`../Remote_Monitoring_of_Plant_Growth_Research.md`](../Remote_Monitoring_of_Plant_Growth_Research.md)

> **Note on Europe PMC & Publisher-Blocked PDFs:** Direct PDF downloads from `europepmc.org/articles/...?pdf=render` returned a Cloudflare anti-bot HTML gate, so complete open-access full texts were retrieved cleanly via Europe PMC's REST `fullTextXML` API (`papers/fulltext_txt/`). Several MDPI/Wiley/Elsevier OpenAlex entries also block unauthenticated PDF downloads; setting a free `OPENALEX_API_KEY` from https://openalex.org/ allows `openalex_cli.py download-pdf` to authenticate against `content.openalex.org`.

## 1. arXiv Preprints (`papers/arxiv/`)

- [`arXiv_2306.04566_2023_ML_Remote_Sensing_IoT_Yield_Prediction.pdf`](arxiv/arXiv_2306.04566_2023_ML_Remote_Sensing_IoT_Yield_Prediction.pdf) (1.96 MB, PDF valid=True)
- [`arXiv_2310.06225_2023_GPT4_Agronomist_Assistant_LLMs.pdf`](arxiv/arXiv_2310.06225_2023_GPT4_Agronomist_Assistant_LLMs.pdf) (0.32 MB, PDF valid=True)
- [`arXiv_2312.00030_2023_AI_in_Sustainable_Vertical_Farming.pdf`](arxiv/arXiv_2312.00030_2023_AI_in_Sustainable_Vertical_Farming.pdf) (0.35 MB, PDF valid=True)
- [`arXiv_2401.10379_2024_Agricultural_Object_Detection_YOLO_Review.pdf`](arxiv/arXiv_2401.10379_2024_Agricultural_Object_Detection_YOLO_Review.pdf) (2.94 MB, PDF valid=True)
- [`arXiv_2405.17465_2024_Information_Fusion_Smart_Agriculture_ML.pdf`](arxiv/arXiv_2405.17465_2024_Information_Fusion_Smart_Agriculture_ML.pdf) (1.79 MB, PDF valid=True)
- [`arXiv_2409.11200_2024_LoRa_Communication_Agriculture_4_0.pdf`](arxiv/arXiv_2409.11200_2024_LoRa_Communication_Agriculture_4_0.pdf) (11.45 MB, PDF valid=True)
- [`arXiv_2411.11285_2024_ZeroShot_Annotation_Instance_Segmentation_Ag.pdf`](arxiv/arXiv_2411.11285_2024_ZeroShot_Annotation_Instance_Segmentation_Ag.pdf) (18.98 MB, PDF valid=True)
- [`arXiv_2503.16628_2025_MobilePlantViT_Plant_Disease.pdf`](arxiv/arXiv_2503.16628_2025_MobilePlantViT_Plant_Disease.pdf) (2.02 MB, PDF valid=True)
- [`arXiv_2504.13099_2025_RF_DETR_vs_YOLOv12_Orchard.pdf`](arxiv/arXiv_2504.13099_2025_RF_DETR_vs_YOLOv12_Orchard.pdf) (3.61 MB, PDF valid=True)
- [`arXiv_2504.16141_2025_Deep_Learning_Meets_Process_Based_Models.pdf`](arxiv/arXiv_2504.16141_2025_Deep_Learning_Meets_Process_Based_Models.pdf) (3.22 MB, PDF valid=True)

## 2. OpenAlex Peer-Reviewed Open-Access PDFs (`papers/openalex/`)

- [`W4287848462_2022_Intelligent_Robots_Fruit_Harvesting_PrecAg.pdf`](openalex/W4287848462_2022_Intelligent_Robots_Fruit_Harvesting_PrecAg.pdf) (3.83 MB, PDF valid=True)
- [`W4385156710_2023_InVivo_Bioristor_Tomato_Water_Management_PrecAg.pdf`](openalex/W4385156710_2023_InVivo_Bioristor_Tomato_Water_Management_PrecAg.pdf) (1.64 MB, PDF valid=True)
- [`W4390497073_2024_Plant_Disease_Detection_Comparative_JBigData.pdf`](openalex/W4390497073_2024_Plant_Disease_Detection_Comparative_JBigData.pdf) (2.75 MB, PDF valid=True)
- [`W4394897042_2024_Evaluation_ML_Precision_Farming_IEEEAccess.pdf`](openalex/W4394897042_2024_Evaluation_ML_Precision_Farming_IEEEAccess.pdf) (4.11 MB, PDF valid=True)
- [`W4400980215_2024_Digitalization_Agriculture_Sustainable_Crop_FrontEnvSci.pdf`](openalex/W4400980215_2024_Digitalization_Agriculture_Sustainable_Crop_FrontEnvSci.pdf) (15.11 MB, PDF valid=True)
- [`W4406488712_2025_DL_Computer_Vision_Plant_Disease_AIReview.pdf`](openalex/W4406488712_2025_DL_Computer_Vision_Plant_Disease_AIReview.pdf) (3.98 MB, PDF valid=True)
- [`W4407406447_2025_IoT_Smart_Precision_Soilless_Agriculture_IEEEAccess.pdf`](openalex/W4407406447_2025_IoT_Smart_Precision_Soilless_Agriculture_IEEEAccess.pdf) (7.16 MB, PDF valid=True)
- [`W4410378289_2025_Integration_Smart_Sensors_IoT_FrontPlantSci.pdf`](openalex/W4410378289_2025_Integration_Smart_Sensors_IoT_FrontPlantSci.pdf) (2.24 MB, PDF valid=True)
- [`W4415172590_2025_Cloud_Edge_Device_Smart_Agriculture_FrontPlantSci.pdf`](openalex/W4415172590_2025_Cloud_Edge_Device_Smart_Agriculture_FrontPlantSci.pdf) (3.09 MB, PDF valid=True)
- [`W7235857447_2026_NextGen_Plant_Wearable_Sensors_MicroNanoSystLett.pdf`](openalex/W7235857447_2026_NextGen_Plant_Wearable_Sensors_MicroNanoSystLett.pdf) (4.88 MB, PDF valid=True)

## 3. Europe PMC Full-Text Papers (`papers/fulltext_txt/`)

- [`PMC10098529_2023_AIoT_Application_Smart_Agriculture_full.txt`](fulltext_txt/PMC10098529_2023_AIoT_Application_Smart_Agriculture_full.txt) (46.7 KB)
- [`PMC10459062_full.txt`](fulltext_txt/PMC10459062_full.txt) (102.2 KB)
- [`PMC11768470_2025_CNN_Applications_Multimodal_Smart_Agriculture_full.txt`](fulltext_txt/PMC11768470_2025_CNN_Applications_Multimodal_Smart_Agriculture_full.txt) (77.2 KB)
- [`PMC11768686_full.txt`](fulltext_txt/PMC11768686_full.txt) (91.5 KB)
- [`PMC12473644_2025_MultiScale_Remote_Sensing_Phenomics_full.txt`](fulltext_txt/PMC12473644_2025_MultiScale_Remote_Sensing_Phenomics_full.txt) (80.3 KB)
- [`PMC12558850_full.txt`](fulltext_txt/PMC12558850_full.txt) (76.9 KB)
- [`PMC13196313_2026_RekSurv_Plant_Infectious_Disease_Onset_full.txt`](fulltext_txt/PMC13196313_2026_RekSurv_Plant_Infectious_Disease_Onset_full.txt) (30.1 KB)
- [`PMC13587726_2026_TOTEM_Solar_Powered_Aeroponic_System_full.txt`](fulltext_txt/PMC13587726_2026_TOTEM_Solar_Powered_Aeroponic_System_full.txt) (77.4 KB)
- [`PMC13693079_2026_OpenFLRC_SX1280_Continuous_Telemetry_full.txt`](fulltext_txt/PMC13693079_2026_OpenFLRC_SX1280_Continuous_Telemetry_full.txt) (124.9 KB)
- [`PMC13802166_full.txt`](fulltext_txt/PMC13802166_full.txt) (78.6 KB)
- [`PMC13807668_full.txt`](fulltext_txt/PMC13807668_full.txt) (50.3 KB)
- [`PMC6668597_2019_Hydroponic_Solutions_Soilless_Smart_Agriculture_full.txt`](fulltext_txt/PMC6668597_2019_Hydroponic_Solutions_Soilless_Smart_Agriculture_full.txt) (62.9 KB)
- [`PMC7085784_2020_Hybrid_EMD_GRU_Smart_Agriculture_full.txt`](fulltext_txt/PMC7085784_2020_Hybrid_EMD_GRU_Smart_Agriculture_full.txt) (35.0 KB)
- [`PMC7180437_2020_Energy_Efficient_Secure_IoT_WSN_Smart_Agriculture_full.txt`](fulltext_txt/PMC7180437_2020_Energy_Efficient_Secure_IoT_WSN_Smart_Agriculture_full.txt) (33.1 KB)
- [`PMC8434609_2021_Cloud_Fog_Edge_Computing_Smart_Agriculture_full.txt`](fulltext_txt/PMC8434609_2021_Cloud_Fog_Edge_Computing_Smart_Agriculture_full.txt) (56.8 KB)
- [`PMC8897954_2022_Few_Shot_Learning_Smart_Agriculture_full.txt`](fulltext_txt/PMC8897954_2022_Few_Shot_Learning_Smart_Agriculture_full.txt) (33.9 KB)
