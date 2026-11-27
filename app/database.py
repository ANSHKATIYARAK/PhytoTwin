"""Thread-safe SQLite persistence & delay-tolerant sync backlog for PhytoTwin."""

from __future__ import annotations

import json
import math
import sqlite3
import threading
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from .config import Settings


class EdgeDatabase:
    """SQLite edge storage managing telemetry history, sync backlog, phenology, and events."""

    def __init__(self, db_path: Optional[Path] = None) -> None:
        self.db_path = Path(db_path or Settings().DB_PATH)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._init_schema()
        self._seed_growth_history_if_empty()

    def _init_schema(self) -> None:
        with self._lock:
            cur = self._conn.cursor()
            cur.executescript(
                """
                PRAGMA journal_mode=WAL;

                CREATE TABLE IF NOT EXISTS telemetry_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    tick INTEGER NOT NULL,
                    ts TEXT NOT NULL,
                    cultivation_mode TEXT NOT NULL,
                    fault_mode TEXT,
                    payload_json TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS sync_queue (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    seq INTEGER NOT NULL,
                    ts TEXT NOT NULL,
                    payload_b64 TEXT NOT NULL,
                    raw_bytes INTEGER NOT NULL,
                    compressed_bytes INTEGER NOT NULL,
                    compression_ratio REAL NOT NULL,
                    summary_json TEXT NOT NULL,
                    synced INTEGER NOT NULL DEFAULT 0,
                    synced_at TEXT
                );

                CREATE TABLE IF NOT EXISTS growth_history (
                    day INTEGER PRIMARY KEY,
                    ts TEXT NOT NULL,
                    gdd_cum REAL NOT NULL,
                    dli_cum REAL NOT NULL,
                    psa_expected_cm2 REAL NOT NULL,
                    psa_observed_cm2 REAL NOT NULL,
                    biomass_est_g REAL NOT NULL
                );

                CREATE TABLE IF NOT EXISTS event_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    ts TEXT NOT NULL,
                    category TEXT NOT NULL,
                    severity TEXT NOT NULL,
                    message TEXT NOT NULL,
                    details_json TEXT NOT NULL
                );
                """
            )
            self._conn.commit()

    def _seed_growth_history_if_empty(self) -> None:
        """Pre-seed a 14-day daily phenology trajectory per design specification."""
        with self._lock:
            cur = self._conn.cursor()
            count = cur.execute("SELECT COUNT(*) FROM growth_history").fetchone()[0]
            if count > 0:
                return

            settings = Settings()
            a_max = settings.CROP_MAX_PSA_CM2
            a_0 = 6.5
            r = 0.215
            now = datetime.now(timezone.utc)
            gdd_cum = 0.0
            dli_cum = 0.0
            rows = []
            for day in range(1, 15):
                ts = (now - timedelta(days=14 - day)).date().isoformat()
                gdd_cum += 15.5
                dli_cum += 16.4
                psa_exp = a_max / (1.0 + ((a_max - a_0) / a_0) * math.exp(-r * day))
                # Deterministic realistic micro-perturbation around ideal logistic curve
                perturbation = 1.0 + 0.025 * math.sin(day * 0.9)
                psa_obs = round(psa_exp * perturbation, 2)
                biomass = round(psa_obs * settings.BIOMASS_G_PER_CM2_PSA, 2)
                rows.append((day, ts, round(gdd_cum, 1), round(dli_cum, 1), round(psa_exp, 2), psa_obs, biomass))

            cur.executemany(
                """
                INSERT INTO growth_history
                (day, ts, gdd_cum, dli_cum, psa_expected_cm2, psa_observed_cm2, biomass_est_g)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                rows,
            )
            self._conn.commit()

    def insert_telemetry(
        self, tick: int, ts: str, cultivation_mode: str, fault_mode: Optional[str], payload: Dict[str, Any]
    ) -> None:
        with self._lock:
            self._conn.execute(
                """
                INSERT INTO telemetry_log (tick, ts, cultivation_mode, fault_mode, payload_json)
                VALUES (?, ?, ?, ?, ?)
                """,
                (tick, ts, cultivation_mode, fault_mode, json.dumps(payload, separators=(",", ":"))),
            )
            # Keep local raw buffer bounded to 3600 ticks (1 hour @ 1 Hz)
            self._conn.execute(
                "DELETE FROM telemetry_log WHERE id <= (SELECT MAX(id) - 3600 FROM telemetry_log)"
            )
            self._conn.commit()

    def insert_sync_packet(self, entry: Dict[str, Any]) -> int:
        synced_flag = int(bool(entry["synced"]))
        synced_at = entry["ts"] if synced_flag else None
        with self._lock:
            cur = self._conn.execute(
                """
                INSERT INTO sync_queue
                (seq, ts, payload_b64, raw_bytes, compressed_bytes, compression_ratio, summary_json, synced, synced_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    entry["seq"],
                    entry["ts"],
                    entry["payload_b64"],
                    entry["raw_bytes"],
                    entry["compressed_bytes"],
                    entry["compression_ratio"],
                    entry["summary_json"],
                    synced_flag,
                    synced_at,
                ),
            )
            self._conn.commit()
            return int(cur.lastrowid or 0)

    def replay_next_batch(self, batch_size: int = 4) -> int:
        """Synchronize oldest queued packets in FIFO order; returns count flushed."""
        now = datetime.now(timezone.utc).isoformat()
        with self._lock:
            rows = self._conn.execute(
                "SELECT id FROM sync_queue WHERE synced = 0 ORDER BY id ASC LIMIT ?",
                (batch_size,),
            ).fetchall()
            if not rows:
                return 0
            ids = [(now, r["id"]) for r in rows]
            self._conn.executemany(
                "UPDATE sync_queue SET synced = 1, synced_at = ? WHERE id = ?",
                ids,
            )
            self._conn.commit()
            return len(ids)

    def mark_all_synced(self) -> int:
        now = datetime.now(timezone.utc).isoformat()
        with self._lock:
            cur = self._conn.execute(
                "UPDATE sync_queue SET synced = 1, synced_at = ? WHERE synced = 0", (now,)
            )
            self._conn.commit()
            return int(cur.rowcount or 0)

    def fetch_recent_packets(self, limit: int = 20) -> List[Dict[str, Any]]:
        with self._lock:
            rows = self._conn.execute(
                """
                SELECT id, seq, ts, payload_b64, raw_bytes, compressed_bytes, compression_ratio,
                       summary_json, synced, synced_at
                FROM sync_queue
                ORDER BY id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        out = []
        for r in rows:
            out.append(
                {
                    "id": r["id"],
                    "seq": r["seq"],
                    "ts": r["ts"],
                    "payload_b64": r["payload_b64"],
                    "raw_bytes": r["raw_bytes"],
                    "compressed_bytes": r["compressed_bytes"],
                    "compression_ratio": r["compression_ratio"],
                    "summary": json.loads(r["summary_json"]),
                    "synced": bool(r["synced"]),
                    "synced_at": r["synced_at"],
                }
            )
        return out

    def queue_stats(self) -> Dict[str, Any]:
        with self._lock:
            row = self._conn.execute(
                """
                SELECT
                    COUNT(*) AS total,
                    SUM(CASE WHEN synced = 0 THEN 1 ELSE 0 END) AS queued,
                    SUM(CASE WHEN synced = 1 THEN 1 ELSE 0 END) AS synced,
                    AVG(compression_ratio) AS avg_ratio
                FROM sync_queue
                """
            ).fetchone()
            latest = self._conn.execute(
                "SELECT raw_bytes, compressed_bytes, compression_ratio FROM sync_queue ORDER BY id DESC LIMIT 1"
            ).fetchone()
        return {
            "total_packets": int(row["total"] or 0),
            "queued_count": int(row["queued"] or 0),
            "synced_count": int(row["synced"] or 0),
            "avg_compression_ratio": round(float(row["avg_ratio"] or 0.0), 3),
            "last_raw_bytes": int(latest["raw_bytes"]) if latest else 0,
            "last_compressed_bytes": int(latest["compressed_bytes"]) if latest else 0,
        }

    def fetch_growth_history(self) -> List[Dict[str, Any]]:
        with self._lock:
            rows = self._conn.execute(
                "SELECT day, ts, gdd_cum, dli_cum, psa_expected_cm2, psa_observed_cm2, biomass_est_g FROM growth_history ORDER BY day ASC"
            ).fetchall()
        return [dict(r) for r in rows]

    def upsert_growth_day(
        self,
        day: int,
        ts: str,
        gdd_cum: float,
        dli_cum: float,
        psa_expected_cm2: float,
        psa_observed_cm2: float,
        biomass_est_g: float,
    ) -> None:
        with self._lock:
            self._conn.execute(
                """
                INSERT INTO growth_history
                (day, ts, gdd_cum, dli_cum, psa_expected_cm2, psa_observed_cm2, biomass_est_g)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(day) DO UPDATE SET
                    ts=excluded.ts,
                    gdd_cum=excluded.gdd_cum,
                    dli_cum=excluded.dli_cum,
                    psa_expected_cm2=excluded.psa_expected_cm2,
                    psa_observed_cm2=excluded.psa_observed_cm2,
                    biomass_est_g=excluded.biomass_est_g
                """,
                (day, ts, gdd_cum, dli_cum, psa_expected_cm2, psa_observed_cm2, biomass_est_g),
            )
            self._conn.commit()

    def log_event(self, category: str, severity: str, message: str, details: Optional[Dict[str, Any]] = None) -> None:
        ts = datetime.now(timezone.utc).isoformat()
        with self._lock:
            self._conn.execute(
                "INSERT INTO event_log (ts, category, severity, message, details_json) VALUES (?, ?, ?, ?, ?)",
                (ts, category, severity, message, json.dumps(details or {}, separators=(",", ":"))),
            )
            self._conn.commit()

    def fetch_recent_events(self, limit: int = 25) -> List[Dict[str, Any]]:
        with self._lock:
            rows = self._conn.execute(
                "SELECT id, ts, category, severity, message, details_json FROM event_log ORDER BY id DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [
            {
                "id": r["id"],
                "ts": r["ts"],
                "category": r["category"],
                "severity": r["severity"],
                "message": r["message"],
                "details": json.loads(r["details_json"]),
            }
            for r in rows
        ]

    def close(self) -> None:
        with self._lock:
            self._conn.close()


_DEFAULT_DB: Optional[EdgeDatabase] = None


def get_db() -> EdgeDatabase:
    global _DEFAULT_DB
    if _DEFAULT_DB is None:
        _DEFAULT_DB = EdgeDatabase()
    return _DEFAULT_DB
