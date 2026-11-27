"""Unit tests for biophysical equations and coupled telemetry simulator."""

from __future__ import annotations

from app.physics import (
    compute_cwsi,
    compute_dli_mol,
    compute_vpd_kpa,
    logistic_growth_rate,
    penman_monteith_et0_mm_day,
    tetens_vapor_pressure_kpa,
)
from app.telemetry import BiophysicalTwinSimulator, compress_packet, decompress_packet


def test_tetens_vpd_and_et0_physics() -> None:
    es_20 = tetens_vapor_pressure_kpa(20.0)
    assert 2.30 < es_20 < 2.38  # Standard saturation vapor pressure ~2.338 kPa at 20C
    assert compute_vpd_kpa(20.0, 100.0) == 0.0
    vpd_50 = compute_vpd_kpa(25.0, 50.0)
    assert 1.50 < vpd_50 < 1.65

    et0_high_light = penman_monteith_et0_mm_day(24.0, 55.0, ppfd_umol=600.0)
    et0_low_light = penman_monteith_et0_mm_day(24.0, 55.0, ppfd_umol=50.0)
    assert et0_high_light > et0_low_light > 0.0
    assert compute_dli_mol(500.0, photoperiod_hours=16.0) == 28.8


def test_cwsi_and_logistic_rate() -> None:
    cwsi_cool = compute_cwsi(temp_canopy_c=21.2, temp_air_c=22.4, vpd_kpa=1.0, ppfd_umol=460.0)
    cwsi_hot = compute_cwsi(temp_canopy_c=24.4, temp_air_c=22.4, vpd_kpa=1.0, ppfd_umol=460.0)
    assert 0.0 <= cwsi_cool < 0.25
    assert cwsi_hot > 0.70

    r_healthy = logistic_growth_rate(120.0, max_psa_cm2=340.0, stress_modifier=1.0)
    r_stressed = logistic_growth_rate(120.0, max_psa_cm2=340.0, stress_modifier=0.4)
    assert r_healthy > r_stressed > 0.0


def test_simulator_fault_regimes_and_reset() -> None:
    sim = BiophysicalTwinSimulator(cultivation_mode="substrate_soil", seed=7)
    base = sim.read_current(apply_hardware=False)
    assert base["provenance"]["telemetry_source"] == "BIOPHYSICAL SIM"
    assert base["vpd_kpa"] > 0.65

    sim.set_fault("co2_calcium_lock")
    ca_lock = sim.read_current(apply_hardware=False)
    assert ca_lock["co2_ppm"] > 1200.0
    assert ca_lock["vpd_kpa"] < 0.45
    assert 1.6 <= ca_lock["ec_ms_cm"] <= 2.4
    assert "co2_ppm" in ca_lock["provenance"]["override_channels"]

    sim.set_fault("ec_drift")
    ec1 = sim.read_current(apply_hardware=False)["ec_ms_cm"]
    ec2 = sim.read_current(apply_hardware=False)["ec_ms_cm"]
    assert ec2 > ec1

    sim.set_fault("reset")
    recovered = sim.read_current(apply_hardware=False)
    assert recovered["fault_active"] is None
    assert 1.7 <= recovered["ec_ms_cm"] <= 2.3


def test_packet_compression_under_1kb() -> None:
    sample = {"seq": 1, "t": {"ec": 2.01, "vpd": 0.92, "cwsi": 0.14}, "dx": {"c": "NOMINAL"}}
    comp = compress_packet(sample)
    assert comp["compressed_bytes"] < 1024
    assert decompress_packet(comp["payload_b64"]) == sample
