/*
 * PhytoTwin ESP32 Edge Sensor & Actuator Node (v1.0)
 * --------------------------------------------------
 * Streams 1 Hz JSON-line telemetry over USB Serial (115200 baud) compatible
 * directly with app/hardware.py (`SerialSensorBridge`), and accepts downstream
 * actuator command JSON lines emitted by PhytoTwin DiagnosticEngine.
 *
 * Wiring (default):
 *   - DHT22 Air Temp / RH        -> GPIO 4
 *   - Capacitive Soil Moisture   -> GPIO 34 (ADC1_CH6)
 *   - LDR / Analog Light Sensor  -> GPIO 35 (ADC1_CH7)
 *   - Optional Analog EC/TDS*    -> GPIO 32 (ADC1_CH4) (*use galvanic isolator!)
 *   - Relay 1 (Irrigation Valve) -> GPIO 25
 *   - Relay 2 (Canopy Fan PWM)   -> GPIO 26
 *   - Relay 3 (Aeration AirPump) -> GPIO 27
 *
 * Reference note (PMC11768686): Submerged EC/pH probes share solution conductivity;
 * use an optically/galvanically isolated analog carrier board when reading EC + pH.
 */

#include <Arduino.h>
#include <DHT.h>

#define DHTPIN 4
#define DHTTYPE DHT22

#define PIN_SOIL_ADC 34
#define PIN_LIGHT_ADC 35
#define PIN_EC_ADC 32

#define PIN_RELAY_VALVE 25
#define PIN_PWM_FAN 26
#define PIN_RELAY_AIR 27

// 2-point calibration constants for capacitive VWC probe (dry in air vs wet soil)
const int SOIL_ADC_DRY = 3150;
const int SOIL_ADC_WET = 1350;

DHT dht(DHTPIN, DHTTYPE);

unsigned long lastEmitMs = 0;
String rxBuffer = "";

float readSoilVwcPct() {
  long sum = 0;
  for (int i = 0; i < 8; i++) {
    sum += analogRead(PIN_SOIL_ADC);
    delay(4);
  }
  float raw = sum / 8.0f;
  float pct = 100.0f * (SOIL_ADC_DRY - raw) / float(SOIL_ADC_DRY - SOIL_ADC_WET);
  return constrain(pct, 0.0f, 100.0f);
}

float readApproxPpfd() {
  int raw = analogRead(PIN_LIGHT_ADC);
  // Rough linear calibration scaled to indoor LED tray range (0 - 900 umol/m^2/s)
  return constrain((raw / 4095.0f) * 900.0f, 0.0f, 1200.0f);
}

void handleActuatorJson(const String& line) {
  if (line.indexOf("PULSE_ON") >= 0 || line.indexOf("\"irrigation_valve\":\"OPEN\"") >= 0) {
    digitalWrite(PIN_RELAY_VALVE, HIGH);
  } else if (line.indexOf("\"irrigation_valve\":\"CLOSE\"") >= 0) {
    digitalWrite(PIN_RELAY_VALVE, LOW);
  }

  if (line.indexOf("\"fan_pwm\":85") >= 0) {
    analogWrite(PIN_PWM_FAN, 217);  // ~85% duty
  } else if (line.indexOf("NOMINAL_PID_HOLD") >= 0) {
    analogWrite(PIN_PWM_FAN, 102);  // ~40% nominal airflow
  }

  if (line.indexOf("\"air_stone_pump_pwm\":100") >= 0) {
    digitalWrite(PIN_RELAY_AIR, HIGH);
  }
}

void setup() {
  Serial.begin(115200);
  analogReadResolution(12);
  dht.begin();

  pinMode(PIN_RELAY_VALVE, OUTPUT);
  pinMode(PIN_PWM_FAN, OUTPUT);
  pinMode(PIN_RELAY_AIR, OUTPUT);
  digitalWrite(PIN_RELAY_VALVE, LOW);
  digitalWrite(PIN_RELAY_AIR, HIGH);
  analogWrite(PIN_PWM_FAN, 102);
}

void loop() {
  while (Serial.available() > 0) {
    char c = (char)Serial.read();
    if (c == '\n') {
      rxBuffer.trim();
      if (rxBuffer.length() > 0) {
        handleActuatorJson(rxBuffer);
      }
      rxBuffer = "";
    } else if (rxBuffer.length() < 256) {
      rxBuffer += c;
    }
  }

  unsigned long now = millis();
  if (now - lastEmitMs >= 1000) {
    lastEmitMs = now;
    float rh = dht.readHumidity();
    float tempAir = dht.readTemperature();
    float vwc = readSoilVwcPct();
    float ppfd = readApproxPpfd();

    Serial.print("{\"vwc_pct\":");
    Serial.print(vwc, 2);
    Serial.print(",\"ppfd_umol\":");
    Serial.print(ppfd, 1);
    if (!isnan(tempAir) && !isnan(rh)) {
      Serial.print(",\"temp_air_c\":");
      Serial.print(tempAir, 2);
      Serial.print(",\"rh_pct\":");
      Serial.print(rh, 2);
    }
    Serial.println("}");
  }
}
