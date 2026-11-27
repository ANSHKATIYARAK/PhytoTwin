# PhytoTwin ESP32 Hardware Integration

`esp32_sensor_node/esp32_sensor_node.ino` turns any standard ESP32 board (with optional DHT22, capacitive VWC probe, and LDR/BH1750) into a plug-and-play USB-serial hardware node for PhytoTwin (`115200` baud).

## Channel Provenance Guarantee
PhytoTwin strictly separates physical probe channels from simulated channels:
- Fields emitted in JSON lines by the ESP32 (`vwc_pct`, `temp_air_c`, `rh_pct`, `ppfd_umol`) are badged **`USB ESP32`** in Panel 3.
- Unattached laboratory sensors (`fv_fm`, `cwsi`, `do_mg_l`, `no3_ppm`, `ca_ppm`) remain badged **`BIOPHYSICAL SIM`**.
- Demo fault injection temporarily marks only targeted fault channels as **`SIM OVERRIDE`**.

## Hardware Notes (from `PMC11768686`)
- Always isolate analog EC and glass pH probes galvanically in hydroponic tanks to eliminate ground-loop interference across submerged probes.
- Calibrate `SOIL_ADC_DRY` and `SOIL_ADC_WET` for your exact substrate/pot geometry before field logging.

## Enabling in PhytoTwin
Install `pyserial` (`uv pip install pyserial`), flash `esp32_sensor_node.ino`, connect over USB, and enable **USB ESP32 + Sim** in the UI header (or set `PHYTOTWIN_SERIAL_PORT=COM3`).
