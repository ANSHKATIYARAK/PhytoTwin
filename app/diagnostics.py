"""Diagnostic intelligence engine for PhytoTwin.

Implements three peer-reviewed-aligned online algorithms:

1. Cross-modal Kalman soft-sensor & bio-fouling/drift detector (shared across EC & pH probes).
2. Physiological cross-stress disambiguation classifier (High-CO2 Calcium Lock,
   Root Hypoxia/Waterlogging, Substrate Drought, True Salinity, Probe Fault, Nominal).
3. Dual-clock GDD/DLI + Verhulst-Pearl scalar Kalman harvest-window assimilator.
"""

from __future__ import annotations

import math
from collections import deque
from typing import Any, Deque, Dict, Optional

from .config import Settings
from .physics import logistic_growth_rate


class ScalarKalmanProbeMonitor:
    """1D Kalman soft-sensor with cross-modal physiological fault gating & drift detection."""

    def __init__(
        self,
        name: str,
        nominal_init: float,
        low_bound: float,
        high_bound: float,
        drift_delta_thresh: float = 0.30,
        step_thresh: float = 0.45,
        flatline_std_thresh: float = 0.002,
        q_process: float = 1e-4,
        r_meas: float = 0.02,
        window_size: int = 10,
    ) -> None:
        self.name = name
        self.nominal_init = nominal_init
        self.low_bound = low_bound
        self.high_bound = high_bound
        self.drift_delta_thresh = drift_delta_thresh
        self.step_thresh = step_thresh
        self.flatline_std_thresh = flatline_std_thresh
        self.q_process = q_process
        self.r_meas = r_meas
        self.window_size = window_size

        self.window: Deque[float] = deque(maxlen=window_size)
        self.x_hat: float = nominal_init
        self.p_cov: float = 0.05
        self.trust_pct: float = 98.0
        self.fault_active: bool = False
        self.fault_reason: Optional[str] = None
        self._healthy_recovery_streak: int = 0

    def reset(self) -> None:
        self.window.clear()
        self.x_hat = self.nominal_init
        self.p_cov = 0.05
        self.trust_pct = 98.0
        self.fault_active = False
        self.fault_reason = None
        self._healthy_recovery_streak = 0

    def update(
        self,
        raw_val: float,
        plant_healthy: bool,
        et0_delta: float = 0.0,
    ) -> Dict[str, Any]:
        """Run Kalman prediction + cross-modal anomaly detection + gated update."""
        # 1. Process prediction driven by gentle ET0 concentration shift
        x_pred = self.x_hat + 0.002 * et0_delta
        p_pred = self.p_cov + self.q_process

        self.window.append(raw_val)
        n = len(self.window)
        vals = list(self.window)
        mean_w = sum(vals) / n
        std_w = math.sqrt(sum((v - mean_w) ** 2 for v in vals) / n) if n > 1 else 0.0
        trend_delta = abs(vals[-1] - vals[0]) if n >= 2 else 0.0
        innovation = abs(raw_val - x_pred)

        # 2. Temporal & static probe anomaly signatures
        out_of_bounds = raw_val > self.high_bound or raw_val < self.low_bound
        monotonic_drift = n >= 6 and trend_delta > self.drift_delta_thresh
        step_spike = n >= 2 and innovation > self.step_thresh
        flatline_fouling = n >= self.window_size and std_w < self.flatline_std_thresh

        # Hysteresis for clean recovery once probe stabilizes back inside nominal window
        if (
            not out_of_bounds
            and innovation <= 0.28
            and (n < self.window_size or std_w >= self.flatline_std_thresh)
        ):
            self._healthy_recovery_streak += 1
        else:
            self._healthy_recovery_streak = 0

        anomaly_detected = out_of_bounds or monotonic_drift or step_spike or flatline_fouling

        if anomaly_detected and plant_healthy and self._healthy_recovery_streak < 3:
            self.fault_active = True
            if flatline_fouling:
                self.fault_reason = "Zero-variance bio-fouling / frozen probe while plant bio-signals remain healthy"
            elif monotonic_drift:
                self.fault_reason = f"Monotonic calibration drift ({trend_delta:.2f} delta) uncorroborated by plant stress"
            elif step_spike:
                self.fault_reason = f"Step offset spike (innovation {innovation:.2f}) uncorroborated by plant stress"
            else:
                self.fault_reason = f"Out-of-bounds reading ({raw_val:.2f}) while CWSI/FvFm remain healthy"

            # Gate measurement (K -> 0): reject corrupted probe reading from state estimate
            norm_res = min(4.0, max(innovation, trend_delta) / max(self.step_thresh, 0.1))
            target_trust = max(18.0, 92.0 * math.exp(-0.55 * norm_res))
            self.trust_pct = round(max(18.0, 0.55 * self.trust_pct + 0.45 * target_trust), 1)
            self.x_hat = x_pred
            self.p_cov = p_pred
        else:
            if self._healthy_recovery_streak >= 3 or (not plant_healthy and not flatline_fouling):
                self.fault_active = False
                self.fault_reason = None

            # Normal Kalman measurement update; boost Q when plant stress corroborates real step change
            if not self.window or n == 1:
                self.x_hat = raw_val
            else:
                effective_p = max(p_pred, 0.08) if (anomaly_detected and not plant_healthy) else p_pred
                k_gain = effective_p / (effective_p + self.r_meas)
                self.x_hat = x_pred + k_gain * (raw_val - x_pred)
                self.p_cov = (1.0 - k_gain) * effective_p

            target_trust = 98.0 if not anomaly_detected else 89.0
            self.trust_pct = round(min(99.0, 0.65 * self.trust_pct + 0.35 * target_trust), 1)

        return {
            "raw": round(raw_val, 3),
            "soft_estimate": round(self.x_hat, 3),
            "fault": self.fault_active,
            "reason": self.fault_reason,
            "trust_pct": self.trust_pct,
            "window_std": round(std_w, 4),
            "innovation": round(innovation, 4),
        }


class HarvestAssimilator:
    """Scalar Kalman state assimilator combining GDD/DLI phenology with CV PSA."""

    def __init__(
        self,
        init_psa_cm2: float = 105.0,
        init_gdd_cum: float = 217.0,
        init_dli_cum: float = 230.0,
    ) -> None:
        self.settings = Settings()
        self.psa_hat: float = init_psa_cm2
        self.p_cov: float = 4.0
        self.gdd_cum: float = init_gdd_cum
        self.dli_cum: float = init_dli_cum

    def step(
        self,
        telemetry: Dict[str, Any],
        cv: Dict[str, Any],
        stress_modifier: float,
        dt_days: float = 1.0 / 86400.0,
    ) -> Dict[str, Any]:
        """Advance phenology and assimilate observed CV PSA into logistic biomass state."""
        t_air = float(telemetry.get("temp_air_c", 22.0))
        dli_day = float(telemetry.get("dli_mol", 16.0))
        daily_gdd = max(0.0, t_air - self.settings.CROP_T_BASE_C)

        # Accumulate thermal & radiation integrals over step dt_days
        self.gdd_cum += daily_gdd * dt_days
        self.dli_cum += dli_day * dt_days

        # Prediction via Verhulst-Pearl logistic law scaled by biological stress factor
        rate_cm2_day = logistic_growth_rate(
            self.psa_hat,
            max_psa_cm2=self.settings.CROP_MAX_PSA_CM2,
            intrinsic_rate_per_day=0.215,
            stress_modifier=stress_modifier,
        )
        psa_pred = min(self.settings.CROP_MAX_PSA_CM2 * 0.99, self.psa_hat + rate_cm2_day * dt_days)
        q_model = 0.25 * max(dt_days * 10.0, 0.05)
        p_pred = self.p_cov + q_model

        # Scalar Kalman assimilation of observed CV PSA
        psa_obs = float(cv.get("psa_cm2", 0.0))
        if psa_obs > 5.0:
            r_cv = 18.0
            k_gain = p_pred / (p_pred + r_cv)
            self.psa_hat = max(5.0, psa_pred + k_gain * (psa_obs - psa_pred))
            self.p_cov = (1.0 - k_gain) * p_pred
        else:
            self.psa_hat = psa_pred
            self.p_cov = p_pred

        # Analytical time remaining to target harvest maturity (85% A_max)
        a_max = self.settings.CROP_MAX_PSA_CM2
        a_target = 0.85 * a_max
        r_eff = max(0.03, 0.215 * max(0.15, min(1.15, stress_modifier)))
        if self.psa_hat >= a_target:
            days_psa = 0.0
        else:
            ratio = (a_target * (a_max - self.psa_hat)) / max(self.psa_hat * (a_max - a_target), 1e-6)
            days_psa = max(0.0, math.log(max(ratio, 1.0)) / r_eff)

        days_gdd = max(0.0, self.settings.CROP_GDD_TARGET - self.gdd_cum) / max(daily_gdd * max(0.4, stress_modifier), 2.0)
        days_dli = max(0.0, self.settings.CROP_DLI_TARGET - self.dli_cum) / max(dli_day * max(0.4, stress_modifier), 2.0)

        days_remaining = round(0.55 * days_psa + 0.30 * days_gdd + 0.15 * days_dli, 1)
        projected_biomass_g = round(self.psa_hat * self.settings.BIOMASS_G_PER_CM2_PSA, 1)

        return {
            "days_to_harvest": days_remaining,
            "projected_biomass_g": projected_biomass_g,
            "psa_kalman_cm2": round(self.psa_hat, 2),
            "gdd_cum": round(self.gdd_cum, 1),
            "dli_cum": round(self.dli_cum, 1),
            "stress_growth_modifier": round(stress_modifier, 3),
        }


class DiagnosticEngine:
    """Integrated multi-modal edge diagnostic engine."""

    def __init__(self, init_psa_cm2: float = 105.0, init_gdd_cum: float = 217.0, init_dli_cum: float = 230.0) -> None:
        self.ec_monitor = ScalarKalmanProbeMonitor(
            name="ec_ms_cm",
            nominal_init=2.0,
            low_bound=1.0,
            high_bound=2.8,
            drift_delta_thresh=0.30,
            step_thresh=0.45,
            flatline_std_thresh=0.002,
            q_process=1e-4,
            r_meas=0.02,
            window_size=10,
        )
        self.ph_monitor = ScalarKalmanProbeMonitor(
            name="ph",
            nominal_init=6.0,
            low_bound=5.0,
            high_bound=7.2,
            drift_delta_thresh=0.40,
            step_thresh=0.50,
            flatline_std_thresh=0.002,
            q_process=1e-4,
            r_meas=0.02,
            window_size=10,
        )
        self.harvest = HarvestAssimilator(
            init_psa_cm2=init_psa_cm2,
            init_gdd_cum=init_gdd_cum,
            init_dli_cum=init_dli_cum,
        )

    def reset_probes(self) -> None:
        self.ec_monitor.reset()
        self.ph_monitor.reset()

    def _classify_cross_stress(
        self,
        telemetry: Dict[str, Any],
        cv: Dict[str, Any],
        ec_probe: Dict[str, Any],
        ph_probe: Dict[str, Any],
    ) -> Dict[str, Any]:
        co2 = float(telemetry.get("co2_ppm", 600.0))
        vpd = float(telemetry.get("vpd_kpa", 0.9))
        ec_trusted = float(ec_probe["soft_estimate"])
        cwsi = float(telemetry.get("cwsi", 0.15))
        fv_fm = float(telemetry.get("fv_fm", 0.80))
        do = float(telemetry.get("do_mg_l", 7.5))
        vwc = float(telemetry.get("vwc_pct", 52.0))
        strain = float(telemetry.get("stem_strain_um", 0.0))
        mode = str(telemetry.get("cultivation_mode", "substrate_soil"))

        inner = float(cv.get("inner_stress_idx", 0.0))
        outer = float(cv.get("outer_stress_idx", 0.0))
        necrosis = float(cv.get("leaf_necrosis_pct", 0.0))

        # 1. High-CO2 / Low-VPD Calcium-Lock Tipburn
        inner_dominant = inner > 1.5 * outer and inner > 0.12
        if co2 > 1200.0 and vpd < 0.45 and 1.5 <= ec_trusted <= 2.5 and cwsi > 0.28:
            conf = 0.94 if inner_dominant else 0.82
            return {
                "code": "HIGH_CO2_CALCIUM_LOCK",
                "diagnosis": "High CO₂ Calcium-Lock (Tipburn)",
                "severity": "HIGH",
                "confidence": conf,
                "explanation": (
                    f"CO₂ ({co2:.0f} ppm > 1200) and low VPD ({vpd:.2f} kPa < 0.45) suppress "
                    f"transpiration-driven Ca²⁺ delivery to inner meristematic leaves despite "
                    f"nominal EC ({ec_trusted:.2f} mS/cm)."
                ),
                "recommended_action": "Increase canopy airflow & dehumidify to lift VPD to 0.75 kPa; DO NOT add fertilizer.",
                "actuator_command": {
                    "fan_pwm": 85,
                    "dehumidifier": "ON",
                    "vpd_target_kpa": 0.75,
                    "nutrient_dosing": "HOLD",
                },
            }

        # 2. Root Hypoxia / Waterlogging
        waterlogged = do < 5.0 or (mode == "substrate_soil" and vwc > 80.0)
        if waterlogged and fv_fm < 0.72 and cwsi > 0.45:
            return {
                "code": "ROOT_HYPOXIA",
                "diagnosis": "Root Hypoxia / Waterlogging",
                "severity": "CRITICAL",
                "confidence": 0.95,
                "explanation": (
                    f"Root oxygen depletion (DO {do:.2f} mg/L, VWC {vwc:.1f}%) triggered "
                    f"PSII efficiency collapse (Fv/Fm {fv_fm:.3f}) and stomatal closure (CWSI {cwsi:.2f})."
                ),
                "recommended_action": "Halt irrigation immediately, maximize aeration pump, and open drainage purge.",
                "actuator_command": {
                    "irrigation_valve": "CLOSE",
                    "air_stone_pump_pwm": 100,
                    "drain_purge": "OPEN",
                },
            }

        # 3. Substrate Drought Stress
        if vwc < 25.0 and cwsi > 0.45 and strain < -4.0 and do >= 5.0:
            return {
                "code": "SUBSTRATE_DROUGHT",
                "diagnosis": "Substrate Drought Stress",
                "severity": "HIGH",
                "confidence": 0.92,
                "explanation": (
                    f"Low volumetric water content ({vwc:.1f}% < 25%) caused negative stem turgor "
                    f"shrinkage ({strain:.1f} um) and canopy heat rise (CWSI {cwsi:.2f})."
                ),
                "recommended_action": "Trigger targeted 15s fertigation pulse until VWC recovers into 40–55% window.",
                "actuator_command": {
                    "irrigation_valve": "PULSE_ON",
                    "pulse_duration_s": 15,
                    "vwc_target_pct": 48.0,
                },
            }

        # 4. Genuine Osmotic / Salinity Distress (strictly gated against probe bio-fouling drift)
        if (not ec_probe["fault"]) and ec_trusted > 2.8 and cwsi > 0.38 and fv_fm < 0.76 and strain < -2.5:
            return {
                "code": "OSMOTIC_SALINITY",
                "diagnosis": "Salinity / Osmotic Distress",
                "severity": "HIGH",
                "confidence": 0.91,
                "explanation": (
                    f"Sustained high EC ({ec_trusted:.2f} mS/cm) corroborated by turgor contraction "
                    f"({strain:.1f} um) and depressed Fv/Fm ({fv_fm:.3f})."
                ),
                "recommended_action": "Dilute reservoir with RO/fresh water and lock nutrient dosing pumps.",
                "actuator_command": {
                    "fresh_water_dilution_valve": "OPEN",
                    "dosing_ec_pump": "LOCKED",
                    "ec_target_ms_cm": 2.0,
                },
            }

        # 5. Sensor Calibration / Bio-Fouling Fault (suppressed false salinity alarm!)
        if ec_probe["fault"] or ph_probe["fault"]:
            fault_src = "EC" if ec_probe["fault"] else "pH"
            reason = ec_probe["reason"] if ec_probe["fault"] else ph_probe["reason"]
            return {
                "code": "PROBE_FOULING_FAULT",
                "diagnosis": f"{fault_src} Probe Bio-Fouling / Drift Fault",
                "severity": "WARNING",
                "confidence": 0.93,
                "explanation": (
                    f"{reason}. Biological canopy signals remain nominal (Fv/Fm {fv_fm:.3f}, "
                    f"CWSI {cwsi:.2f}); false osmotic alarm suppressed via Kalman Soft-Sensor ({ec_trusted:.2f} mS/cm)."
                ),
                "recommended_action": f"Inhibit automated {fault_src} dosing and schedule probe cleaning/recalibration.",
                "actuator_command": {
                    "ec_dosing_pump": "INHIBITED",
                    "control_source": "KALMAN_SOFT_SENSOR",
                    "maintenance_alert": f"CLEAN_RECALIBRATE_{fault_src}_PROBE",
                },
            }

        # 6. Optimal / Nominal Growth
        return {
            "code": "NOMINAL",
            "diagnosis": "Nominal – No stress detected",
            "severity": "OK",
            "confidence": 0.96,
            "explanation": (
                f"Root-zone (EC {ec_trusted:.2f} mS/cm, DO {do:.2f} mg/L), microclimate "
                f"(VPD {vpd:.2f} kPa), and physiology (Fv/Fm {fv_fm:.3f}, CWSI {cwsi:.2f}) are aligned."
            ),
            "recommended_action": "Maintain nominal closed-loop PID fertigation and climate schedule.",
            "actuator_command": {"status": "NOMINAL_PID_HOLD", "necrosis_pct": round(necrosis, 2)},
        }

    def run_all(
        self,
        telemetry: Dict[str, Any],
        cv: Dict[str, Any],
        dt_days: float = 1.0 / 86400.0,
    ) -> Dict[str, Any]:
        """Run probe-drift Kalman soft-sensor, cross-stress classifier, and harvest assimilator."""
        fv_fm = float(telemetry.get("fv_fm", 0.80))
        cwsi = float(telemetry.get("cwsi", 0.15))
        strain = float(telemetry.get("stem_strain_um", 0.0))
        et0 = float(telemetry.get("et0_mm_day", 2.5))
        plant_healthy = fv_fm >= 0.75 and cwsi <= 0.28 and strain >= -4.0

        ec_probe = self.ec_monitor.update(
            raw_val=float(telemetry.get("ec_ms_cm", 2.0)),
            plant_healthy=plant_healthy,
            et0_delta=et0 - 2.5,
        )
        ph_probe = self.ph_monitor.update(
            raw_val=float(telemetry.get("ph", 6.0)),
            plant_healthy=plant_healthy,
            et0_delta=0.0,
        )

        stress_diag = self._classify_cross_stress(telemetry, cv, ec_probe, ph_probe)

        # Biological growth modifier reflects true plant physiology (immune to probe drift!)
        if stress_diag["code"] in ("NOMINAL", "PROBE_FOULING_FAULT"):
            stress_mod = 1.0
        elif stress_diag["code"] == "HIGH_CO2_CALCIUM_LOCK":
            stress_mod = 0.72
        else:
            fv_factor = max(0.25, min(1.0, (fv_fm - 0.55) / 0.25))
            cwsi_factor = max(0.25, min(1.0, 1.0 - 0.65 * cwsi))
            stress_mod = round(min(fv_factor, cwsi_factor), 3)

        harvest = self.harvest.step(telemetry, cv, stress_modifier=stress_mod, dt_days=dt_days)

        return {
            "code": stress_diag["code"],
            "diagnosis": stress_diag["diagnosis"],
            "severity": stress_diag["severity"],
            "confidence": stress_diag["confidence"],
            "explanation": stress_diag["explanation"],
            "recommended_action": stress_diag["recommended_action"],
            "actuator_command": stress_diag["actuator_command"],
            "probe_drift": ec_probe["fault"] or ph_probe["fault"],
            "ec_probe": ec_probe,
            "ph_probe": ph_probe,
            "ec_soft_estimate": ec_probe["soft_estimate"],
            "probe_trust_pct": ec_probe["trust_pct"],
            "harvest": harvest,
        }


_DEFAULT_ENGINE: Optional[DiagnosticEngine] = None


def get_engine() -> DiagnosticEngine:
    global _DEFAULT_ENGINE
    if _DEFAULT_ENGINE is None:
        _DEFAULT_ENGINE = DiagnosticEngine()
    return _DEFAULT_ENGINE


def run_all(telemetry: Dict[str, Any], cv: Dict[str, Any], dt_days: float = 1.0 / 86400.0) -> Dict[str, Any]:
    return get_engine().run_all(telemetry, cv, dt_days=dt_days)
