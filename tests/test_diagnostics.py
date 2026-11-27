"""Unit tests for Cross-Stress Disambiguation, Kalman Soft-Sensor, and Harvest Assimilator."""

from __future__ import annotations

from app.diagnostics import DiagnosticEngine


def _nominal_telemetry(**overrides):
    base = {
        "cultivation_mode": "substrate_soil",
        "vwc_pct": 52.0,
        "do_mg_l": 7.6,
        "ec_ms_cm": 2.0,
        "ph": 6.0,
        "no3_ppm": 155.0,
        "ca_ppm": 145.0,
        "temp_air_c": 22.5,
        "rh_pct": 62.0,
        "vpd_kpa": 1.03,
        "et0_mm_day": 2.6,
        "dli_mol": 22.0,
        "co2_ppm": 620.0,
        "cwsi": 0.14,
        "fv_fm": 0.805,
        "stem_strain_um": 2.0,
    }
    base.update(overrides)
    return base


def _nominal_cv(**overrides):
    base = {
        "psa_cm2": 115.0,
        "growth_rate_cm2_day": 11.2,
        "inner_stress_idx": 0.02,
        "outer_stress_idx": 0.02,
        "leaf_chlorosis_pct": 1.0,
        "leaf_necrosis_pct": 0.5,
    }
    base.update(overrides)
    return base


def test_cross_stress_all_physiological_regimes() -> None:
    engine = DiagnosticEngine()

    # 1. Nominal
    dx_ok = engine.run_all(_nominal_telemetry(), _nominal_cv())
    assert dx_ok["code"] == "NOMINAL"
    assert dx_ok["probe_trust_pct"] > 90.0

    # 2. High-CO2 Calcium Lock
    dx_ca = engine.run_all(
        _nominal_telemetry(co2_ppm=1480.0, vpd_kpa=0.34, ec_ms_cm=2.02, cwsi=0.36, fv_fm=0.77),
        _nominal_cv(inner_stress_idx=0.28, outer_stress_idx=0.06),
    )
    assert dx_ca["code"] == "HIGH_CO2_CALCIUM_LOCK"
    assert dx_ca["actuator_command"]["nutrient_dosing"] == "HOLD"

    # 3. Root Hypoxia
    dx_hyp = engine.run_all(
        _nominal_telemetry(do_mg_l=3.2, vwc_pct=88.0, fv_fm=0.64, cwsi=0.58, stem_strain_um=-7.0),
        _nominal_cv(inner_stress_idx=0.22, outer_stress_idx=0.25),
    )
    assert dx_hyp["code"] == "ROOT_HYPOXIA"
    assert dx_hyp["severity"] == "CRITICAL"

    # 4. Substrate Drought
    dx_dry = engine.run_all(
        _nominal_telemetry(vwc_pct=19.0, do_mg_l=7.3, fv_fm=0.73, cwsi=0.62, stem_strain_um=-14.0),
        _nominal_cv(),
    )
    assert dx_dry["code"] == "SUBSTRATE_DROUGHT"

    # 5. Genuine Salinity Distress (plant physiology corroborates elevated EC!)
    eng_sal = DiagnosticEngine()
    for _ in range(4):
        dx_sal = eng_sal.run_all(
            _nominal_telemetry(ec_ms_cm=3.30, fv_fm=0.69, cwsi=0.49, stem_strain_um=-10.5),
            _nominal_cv(),
        )
    assert dx_sal["code"] == "OSMOTIC_SALINITY"
    assert not dx_sal["probe_drift"]


def test_kalman_soft_sensor_suppresses_ec_ramp_and_flatline() -> None:
    engine = DiagnosticEngine()
    # Burn-in healthy ticks
    for _ in range(5):
        engine.run_all(_nominal_telemetry(ec_ms_cm=2.0), _nominal_cv())

    # Ramp EC probe drift while plant physiology remains healthy
    last_dx = {}
    for step in range(1, 10):
        raw_ec = 2.0 + 0.18 * step
        last_dx = engine.run_all(
            _nominal_telemetry(ec_ms_cm=raw_ec, fv_fm=0.80, cwsi=0.15, stem_strain_um=2.0),
            _nominal_cv(),
        )
    assert last_dx["probe_drift"] is True
    assert last_dx["code"] == "PROBE_FOULING_FAULT"  # False Salinity alarm suppressed!
    assert last_dx["probe_trust_pct"] < 65.0
    assert abs(last_dx["ec_soft_estimate"] - 2.0) < 0.25

    # Bio-fouling frozen flatline (10 ticks of exact 3.150 constant with healthy plant)
    eng_flat = DiagnosticEngine()
    for _ in range(3):
        eng_flat.run_all(_nominal_telemetry(ec_ms_cm=2.0), _nominal_cv())
    for _ in range(10):
        flat_dx = eng_flat.run_all(
            _nominal_telemetry(ec_ms_cm=3.150, fv_fm=0.81, cwsi=0.14, stem_strain_um=2.5),
            _nominal_cv(),
        )
    assert flat_dx["probe_drift"] is True
    assert flat_dx["code"] == "PROBE_FOULING_FAULT"
    assert abs(flat_dx["ec_soft_estimate"] - 2.0) < 0.25


def test_harvest_assimilator_immune_to_probe_drift_but_sensitive_to_stress() -> None:
    eng_ok = DiagnosticEngine(init_psa_cm2=110.0)
    dx_ok = eng_ok.run_all(_nominal_telemetry(), _nominal_cv(psa_cm2=112.0), dt_days=0.25)

    eng_drift = DiagnosticEngine(init_psa_cm2=110.0)
    dx_drift = eng_drift.run_all(_nominal_telemetry(ec_ms_cm=3.4), _nominal_cv(psa_cm2=112.0), dt_days=0.25)

    eng_hyp = DiagnosticEngine(init_psa_cm2=110.0)
    dx_hyp = eng_hyp.run_all(
        _nominal_telemetry(do_mg_l=3.0, vwc_pct=88.0, fv_fm=0.63, cwsi=0.60),
        _nominal_cv(psa_cm2=112.0),
        dt_days=0.25,
    )

    assert dx_drift["harvest"]["days_to_harvest"] == dx_ok["harvest"]["days_to_harvest"]
    assert dx_hyp["harvest"]["days_to_harvest"] > dx_ok["harvest"]["days_to_harvest"] + 5.0
