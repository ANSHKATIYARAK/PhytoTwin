"""Biophysical and agronomic equations for the PhytoTwin Digital Twin.

All formulations match peer-reviewed controlled-environment agriculture and FAO-56
standards synthesized in Remote_Monitoring_of_Plant_Growth_Research.md.
"""

from __future__ import annotations

import math


def tetens_vapor_pressure_kpa(temp_c: float) -> float:
    """Compute saturation vapor pressure e_s(T) in kPa via Magnus-Tetens equation."""
    return 0.61078 * math.exp((17.27 * temp_c) / (temp_c + 237.3))


def compute_vpd_kpa(temp_air_c: float, rh_pct: float) -> float:
    """Compute atmospheric Vapor Pressure Deficit (VPD) in kPa."""
    rh_clamped = max(1.0, min(100.0, rh_pct))
    es = tetens_vapor_pressure_kpa(temp_air_c)
    ea = es * (rh_clamped / 100.0)
    return round(max(0.0, es - ea), 4)


def compute_leaf_vpd_kpa(temp_canopy_c: float, temp_air_c: float, rh_pct: float) -> float:
    """Compute leaf-to-air vapor pressure deficit using canopy surface temperature."""
    rh_clamped = max(1.0, min(100.0, rh_pct))
    es_leaf = tetens_vapor_pressure_kpa(temp_canopy_c)
    ea_air = tetens_vapor_pressure_kpa(temp_air_c) * (rh_clamped / 100.0)
    return round(max(0.0, es_leaf - ea_air), 4)


def compute_dli_mol(ppfd_umol: float, photoperiod_hours: float = 16.0) -> float:
    """Integrate instantaneous PPFD (umol/m^2/s) into Daily Light Integral (mol/m^2/day)."""
    return round(max(0.0, ppfd_umol) * photoperiod_hours * 3600.0 * 1e-6, 3)


def penman_monteith_et0_mm_day(
    temp_air_c: float,
    rh_pct: float,
    ppfd_umol: float,
    wind_ms: float = 0.35,
    elev_m: float = 220.0,
) -> float:
    """Compute FAO-56 Penman-Monteith reference evapotranspiration (mm/day).

    Converts chamber/greenhouse PPFD (umol/m^2/s) to shortwave irradiance via
    ~2.05 umol/J PAR conversion and net radiation scaling.
    """
    t = temp_air_c
    es = tetens_vapor_pressure_kpa(t)
    ea = es * (max(1.0, min(100.0, rh_pct)) / 100.0)
    vpd = max(0.0, es - ea)

    # Atmospheric pressure (kPa) & psychrometric constant gamma (kPa/C)
    pressure_kpa = 101.3 * (((293.0 - 0.0065 * elev_m) / 293.0) ** 5.26)
    gamma = 0.000665 * pressure_kpa

    # Slope of saturation vapor pressure curve Delta (kPa/C)
    delta = (4098.0 * es) / ((t + 237.3) ** 2)

    # Shortwave irradiance Rs (W/m^2) -> net radiation Rn (MJ/m^2/day) over photoperiod
    rs_wm2 = max(0.0, ppfd_umol) / 2.05
    rn_mj = 0.65 * rs_wm2 * 0.0864
    soil_flux_g = 0.0

    u2 = max(0.05, wind_ms)
    numerator = 0.408 * delta * (rn_mj - soil_flux_g) + gamma * (900.0 / (t + 273.0)) * u2 * vpd
    denominator = delta + gamma * (1.0 + 0.34 * u2)
    return round(max(0.0, numerator / max(denominator, 1e-6)), 4)


def compute_cwsi(
    temp_canopy_c: float,
    temp_air_c: float,
    vpd_kpa: float,
    ppfd_umol: float = 450.0,
) -> float:
    """Compute empirical Crop Water Stress Index (CWSI in [0, 1]).

    Uses Idso non-water-stressed wet baseline T_wet - T_air = a + b * VPD
    scaled with irradiance load, and dry closed-stomata upper baseline T_dry - T_air.
    """
    rad_scale = max(0.25, min(1.3, ppfd_umol / 450.0))
    dt_wet = (-0.25 - 0.85 * max(0.1, vpd_kpa)) * rad_scale
    dt_dry = 2.6 * rad_scale
    dt_obs = temp_canopy_c - temp_air_c
    denom = max(dt_dry - dt_wet, 0.5)
    cwsi = (dt_obs - dt_wet) / denom
    return round(max(0.0, min(1.0, cwsi)), 4)


def logistic_growth_rate(
    psa_cm2: float,
    max_psa_cm2: float = 340.0,
    intrinsic_rate_per_day: float = 0.24,
    stress_modifier: float = 1.0,
) -> float:
    """Compute instantaneous canopy expansion d(PSA)/dt (cm^2/day) via Verhulst-Pearl law."""
    psa = max(0.5, min(psa_cm2, max_psa_cm2 * 0.999))
    r_eff = max(0.01, intrinsic_rate_per_day * max(0.1, min(1.2, stress_modifier)))
    return round(r_eff * psa * (1.0 - psa / max_psa_cm2), 4)
