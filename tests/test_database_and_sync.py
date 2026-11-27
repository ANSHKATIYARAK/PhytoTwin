"""Unit tests for SQLite EdgeDatabase schema, 14-day history, and blackout FIFO sync."""

from __future__ import annotations

import json
from pathlib import Path

from app.database import EdgeDatabase
from app.telemetry import compress_packet


def test_database_seeds_14_day_history_and_replays_fifo(tmp_path: Path) -> None:
    db = EdgeDatabase(db_path=tmp_path / "test_edge.db")
    try:
        hist = db.fetch_growth_history()
        assert len(hist) == 14
        assert hist[0]["day"] == 1
        assert hist[-1]["day"] == 14
        assert hist[-1]["psa_observed_cm2"] > hist[0]["psa_observed_cm2"]

        # Simulate blackout: insert 6 queued packets
        for seq in range(1, 7):
            pkt = {"seq": seq, "vpd": 0.85, "ec": 2.0}
            comp = compress_packet(pkt)
            assert comp["compressed_bytes"] < 1024
            db.insert_sync_packet(
                {
                    "seq": seq,
                    "ts": f"2026-11-27T10:00:0{seq}Z",
                    "payload_b64": comp["payload_b64"],
                    "raw_bytes": comp["raw_bytes"],
                    "compressed_bytes": comp["compressed_bytes"],
                    "compression_ratio": comp["compression_ratio"],
                    "summary_json": json.dumps(pkt),
                    "synced": False,
                }
            )

        stats = db.queue_stats()
        assert stats["total_packets"] == 6
        assert stats["queued_count"] == 6
        assert stats["synced_count"] == 0

        # Replay first batch FIFO (4 packets)
        replayed_1 = db.replay_next_batch(batch_size=4)
        assert replayed_1 == 4
        assert db.queue_stats()["queued_count"] == 2

        # Replay second batch (remaining 2 packets)
        replayed_2 = db.replay_next_batch(batch_size=4)
        assert replayed_2 == 2
        assert db.queue_stats()["queued_count"] == 0
        assert db.queue_stats()["synced_count"] == 6
    finally:
        db.close()
