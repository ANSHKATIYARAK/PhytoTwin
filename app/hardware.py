"""Optional USB-Serial bridge for live ESP32/STM32 sensor nodes and actuator dispatch.

Preserves strict channel-level provenance so connected physical probes report
``USB ESP32`` while missing lab channels remain explicitly tagged ``BIOPHYSICAL SIM``.
"""

from __future__ import annotations

import json
import threading
from datetime import datetime, timezone
from typing import Any, Dict, Optional

from .config import Settings
from .logger import logger

ALLOWED_HARDWARE_KEYS = {
    "vwc_pct",
    "do_mg_l",
    "ec_ms_cm",
    "ph",
    "no3_ppm",
    "ca_ppm",
    "temp_root_c",
    "ppfd_umol",
    "temp_air_c",
    "rh_pct",
    "co2_ppm",
    "temp_canopy_c",
}


class SerialSensorBridge:
    """Non-blocking background reader/writer for an attached ESP32 USB-serial node."""

    def __init__(self, port: Optional[str] = None, baudrate: Optional[int] = None) -> None:
        settings = Settings()
        self.port = port or settings.SERIAL_PORT
        self.baudrate = baudrate or settings.SERIAL_BAUD
        self.enabled: bool = False
        self.connected: bool = False
        self.last_error: Optional[str] = None
        self.last_packet: Optional[Dict[str, Any]] = None
        self.last_rx_ts: Optional[str] = None
        self.last_actuator_tx: Optional[Dict[str, Any]] = None
        self._serial_conn: Any = None
        self._lock = threading.Lock()
        self._stop_event = threading.Event()
        self._thread: Optional[threading.Thread] = None

    def set_enabled(self, enabled: bool, port: Optional[str] = None) -> Dict[str, Any]:
        """Enable or disable hardware serial polling safely."""
        with self._lock:
            if port:
                self.port = port
            self.enabled = enabled
            if enabled and (self._thread is None or not self._thread.is_alive()):
                self._stop_event.clear()
                self._thread = threading.Thread(target=self._reader_loop, daemon=True)
                self._thread.start()
            elif not enabled:
                self._stop_event.set()
                self.connected = False
                self._close_serial()
        return self.status()

    def _close_serial(self) -> None:
        if self._serial_conn is not None:
            try:
                self._serial_conn.close()
            except Exception:
                pass
            self._serial_conn = None

    def _reader_loop(self) -> None:
        try:
            import serial  # type: ignore[import-not-found]
        except ImportError:
            self.last_error = "pyserial not installed (optional dependency)"
            self.connected = False
            logger.info("Serial bridge enabled cleanly in fallback mode: %s", self.last_error)
            return

        while not self._stop_event.is_set() and self.enabled:
            try:
                if self._serial_conn is None:
                    self._serial_conn = serial.Serial(
                        port=self.port, baudrate=self.baudrate, timeout=1.0
                    )
                    self.connected = True
                    self.last_error = None
                    logger.info("Connected to ESP32 serial node on %s", self.port)

                raw_line = self._serial_conn.readline().decode("utf-8", errors="ignore").strip()
                if raw_line.startswith("{") and raw_line.endswith("}"):
                    parsed = json.loads(raw_line)
                    filtered = {
                        k: float(v)
                        for k, v in parsed.items()
                        if k in ALLOWED_HARDWARE_KEYS and isinstance(v, (int, float))
                    }
                    if filtered:
                        with self._lock:
                            self.last_packet = filtered
                            self.last_rx_ts = datetime.now(timezone.utc).isoformat()
            except Exception as exc:
                self.connected = False
                self.last_error = str(exc)
                self._close_serial()
                self._stop_event.wait(2.0)

    def read_latest(self) -> Optional[Dict[str, float]]:
        """Return latest validated ESP32 sensor fields if bridge is connected."""
        if not self.enabled:
            return None
        with self._lock:
            if not self.connected or not self.last_packet:
                return None
            return dict(self.last_packet)

    def dispatch_actuator(self, command: Dict[str, Any]) -> bool:
        """Forward closed-loop actuation command to ESP32 over serial if connected."""
        self.last_actuator_tx = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "command": command,
            "delivered_hw": False,
        }
        if not self.enabled or not self.connected or self._serial_conn is None:
            return False
        try:
            payload = json.dumps({"actuators": command}) + "\n"
            self._serial_conn.write(payload.encode("utf-8"))
            self.last_actuator_tx["delivered_hw"] = True
            return True
        except Exception as exc:
            self.last_error = str(exc)
            return False

    def status(self) -> Dict[str, Any]:
        with self._lock:
            return {
                "enabled": self.enabled,
                "connected": self.connected,
                "port": self.port,
                "baudrate": self.baudrate,
                "last_rx_ts": self.last_rx_ts,
                "last_error": self.last_error,
                "channels_active": sorted(self.last_packet.keys()) if self.last_packet else [],
            }


_BRIDGE = SerialSensorBridge()


def get_bridge() -> SerialSensorBridge:
    return _BRIDGE


def read_esp32() -> Optional[Dict[str, float]]:
    """Backward-compatible single-call helper reading latest ESP32 packet."""
    return _BRIDGE.read_latest()
