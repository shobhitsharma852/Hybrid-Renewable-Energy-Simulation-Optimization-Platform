"""PV regression against HOMER Pro 3.18.4 exports for the Dhule site.

Fixtures (extracted from HOMER hourly / 1-minute CSV exports, same weather as
projects/dhule): 4,000 kW fixed panel, 21° slope facing south, derating 0.8,
ground reflectance 20%, NOCT 47 °C, η_STC 13%, αp −0.5 %/°C.

Thresholds sit just above the values measured when the HOMER-aligned solar
geometry, thermal balance and kT > 1 reset were implemented; a failure means
PV moved away from HOMER, not that HOMER is being reproduced exactly.

Known difference: in sunrise steps where the sun is within ~1° of the horizon
(1–12 October 06:00 here) HOMER produces more POA than its documented method
gives. These are listed explicitly instead of being forced to match.
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from core.components.pv import PVComponentConfig, PVOrientationSettings, PVTemperatureSettings
from core.simulation import pv_model as pm

FIXTURES = Path(__file__).parent / "fixtures"
LATITUDE, LONGITUDE, TIMEZONE = 20.9042, 74.7749, 5.5

PV_CONFIG = PVComponentConfig(
    capacity_kw_options=[4000.0],
    derating_factor=0.8,
    orientation=PVOrientationSettings(
        use_default_slope=False, panel_slope_deg=21.0,
        use_default_azimuth=False, panel_azimuth_deg=0.0,
        ground_reflectance_pct=20.0,
    ),
    temperature=PVTemperatureSettings(
        enabled=True, temperature_coefficient_pct_per_degC=-0.5,
        nominal_operating_cell_temp_c=47.0, efficiency_stc_pct=13.0,
    ),
)


def _simulate(fixture: str, time_step_hours: float) -> pd.DataFrame:
    frame = pd.read_csv(FIXTURES / fixture)
    timestamps = pd.to_datetime(frame.timestamp)
    lat_r = math.radians(LATITUDE)
    pv, poa, cell, altitude = [], [], [], []
    for ts, ghi_kw_m2, ambient in zip(timestamps, frame.ghi_kw_m2, frame.ambient_temperature_c):
        result = pm.compute_pv_power_from_resource_row(
            resource_row=pd.Series({"timestamp": ts, "ghi": ghi_kw_m2 * 1000.0, "temperature": ambient}),
            pv_config=PV_CONFIG, selected_capacity_kw=4000.0, latitude_deg=LATITUDE,
            longitude_deg=LONGITUDE, timezone_offset_hours=TIMEZONE, time_step_hours=time_step_hours,
        )
        dec_r = math.radians(pm._solar_declination_deg(ts.dayofyear))
        omega_r = math.radians(pm._solar_hour_angle_deg(ts, LONGITUDE, TIMEZONE, time_step_hours))
        pv.append(result.net_power_kw)
        poa.append(result.irradiance_used_kw_per_m2 * 1000.0)
        cell.append(result.cell_temperature_c)
        altitude.append(math.degrees(math.asin(max(-1.0, min(1.0, pm._cos_zenith(lat_r, dec_r, omega_r))))))
    return frame.assign(timestamp=timestamps, pv_kw=pv, poa_w_m2=poa, cell_c=cell, altitude_deg=altitude)


def _rmse(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.sqrt(np.mean((np.asarray(a) - np.asarray(b)) ** 2)))


@pytest.fixture(scope="module")
def hourly() -> pd.DataFrame:
    return _simulate("homer_dhule_pv_60min.csv", 1.0)


@pytest.fixture(scope="module")
def one_minute() -> pd.DataFrame:
    return _simulate("homer_dhule_pv_1min_3days.csv", 1.0 / 60.0)


@pytest.mark.parametrize("data_name, rmse_kw, poa_rmse_w_m2", [
    ("hourly", 7.5, 2.5),
    ("one_minute", 8.5, 2.7),
])
def test_pv_matches_homer_export(request, data_name, rmse_kw, poa_rmse_w_m2) -> None:
    f = request.getfixturevalue(data_name)
    error = f.pv_kw - f.homer_pv_kw

    assert abs(error.sum()) / f.homer_pv_kw.sum() < 0.001
    assert _rmse(f.pv_kw, f.homer_pv_kw) < rmse_kw
    assert _rmse(f.poa_w_m2, f.homer_incident_solar_kw_m2 * 1000.0) < poa_rmse_w_m2

    sunlit = f.homer_incident_solar_kw_m2 > 0.001
    assert _rmse(f.cell_c[sunlit], f.homer_cell_temperature_c[sunlit]) < 0.15

    daylight = f.homer_solar_altitude_deg > 1.0
    assert (f.altitude_deg - f.homer_solar_altitude_deg)[daylight].abs().max() < 0.02


@pytest.mark.parametrize("data_name, known_hours", [
    ("hourly", {f"10-{day:02d} 06" for day in range(1, 13)}),
    ("one_minute", {"10-05 06", "12-18 07"}),
])
def test_large_pv_differences_only_in_known_sunrise_hours(request, data_name, known_hours) -> None:
    f = request.getfixturevalue(data_name)
    large = f[(f.pv_kw - f.homer_pv_kw).abs() > 50.0]

    assert set(large.timestamp.dt.strftime("%m-%d %H")) <= known_hours
