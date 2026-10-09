from __future__ import annotations

import math

import pandas as pd
import pytest

from core.components.pv import PVComponentConfig, PVTemperatureSettings
from core.simulation import pv_model as pm
from core.simulation.pv_model import (
    compute_cell_temperature_c,
    compute_pv_power_for_timestep,
    compute_pv_power_from_resource_row,
    simulate_pv_timeseries,
)


def make_pv_config(
    *,
    enabled: bool = True,
    derating_factor: float = 0.95,
    temp_coeff_pct_per_degC: float = -0.4,
    noct_c: float = 45.0,
    temp_enabled: bool = True,
) -> PVComponentConfig:
    return PVComponentConfig(
        enabled=enabled,
        capacity_kw_options=[100.0],
        derating_factor=derating_factor,
        temperature=PVTemperatureSettings(
            enabled=temp_enabled,
            temperature_coefficient_pct_per_degC=temp_coeff_pct_per_degC,
            nominal_operating_cell_temp_c=noct_c,
        ),
    )


def test_compute_cell_temperature_increases_with_irradiance() -> None:
    tc_low = compute_cell_temperature_c(
        ambient_temperature_c=25.0,
        irradiance_kw_per_m2=0.2,
        nominal_operating_cell_temp_c=45.0,
        efficiency_stc_pct=13.0,
        temperature_coefficient_pct_per_degC=-0.5,
    )
    tc_high = compute_cell_temperature_c(
        ambient_temperature_c=25.0,
        irradiance_kw_per_m2=1.0,
        nominal_operating_cell_temp_c=45.0,
        efficiency_stc_pct=13.0,
        temperature_coefficient_pct_per_degC=-0.5,
    )

    assert tc_high > tc_low
    assert tc_low >= 25.0


def test_zero_irradiance_gives_zero_power() -> None:
    pv = make_pv_config()

    result = compute_pv_power_for_timestep(
        irradiance_input_value=0.0,
        ambient_temperature_c=25.0,
        pv_config=pv,
        selected_capacity_kw=100.0,
    )

    assert result.net_power_kw == pytest.approx(0.0, abs=1e-9)


def test_higher_irradiance_gives_higher_power() -> None:
    pv = make_pv_config()

    low_result = compute_pv_power_for_timestep(
        irradiance_input_value=300.0,
        ambient_temperature_c=25.0,
        pv_config=pv,
        selected_capacity_kw=100.0,
    )
    high_result = compute_pv_power_for_timestep(
        irradiance_input_value=900.0,
        ambient_temperature_c=25.0,
        pv_config=pv,
        selected_capacity_kw=100.0,
    )

    assert high_result.net_power_kw > low_result.net_power_kw


def test_higher_temperature_reduces_power_when_temp_enabled() -> None:
    pv = make_pv_config(temp_enabled=True, temp_coeff_pct_per_degC=-0.4)

    cool_result = compute_pv_power_for_timestep(
        irradiance_input_value=1000.0,
        ambient_temperature_c=20.0,
        pv_config=pv,
        selected_capacity_kw=100.0,
    )
    hot_result = compute_pv_power_for_timestep(
        irradiance_input_value=1000.0,
        ambient_temperature_c=40.0,
        pv_config=pv,
        selected_capacity_kw=100.0,
    )

    assert hot_result.cell_temperature_c > cool_result.cell_temperature_c
    assert hot_result.net_power_kw < cool_result.net_power_kw


def test_temperature_disabled_ignores_temperature_penalty() -> None:
    pv = make_pv_config(temp_enabled=False, temp_coeff_pct_per_degC=-0.4)

    cool_result = compute_pv_power_for_timestep(
        irradiance_input_value=1000.0,
        ambient_temperature_c=20.0,
        pv_config=pv,
        selected_capacity_kw=100.0,
    )
    hot_result = compute_pv_power_for_timestep(
        irradiance_input_value=1000.0,
        ambient_temperature_c=40.0,
        pv_config=pv,
        selected_capacity_kw=100.0,
    )

    assert cool_result.temperature_correction_factor == pytest.approx(1.0)
    assert hot_result.temperature_correction_factor == pytest.approx(1.0)
    assert hot_result.net_power_kw == pytest.approx(cool_result.net_power_kw, rel=1e-9)


def test_disabled_pv_returns_zero_output() -> None:
    pv = make_pv_config(enabled=False)

    result = compute_pv_power_for_timestep(
        irradiance_input_value=1000.0,
        ambient_temperature_c=25.0,
        pv_config=pv,
        selected_capacity_kw=100.0,
    )

    assert result.net_power_kw == pytest.approx(0.0)
    assert result.rated_capacity_kw == pytest.approx(0.0)


def test_w_per_m2_input_is_normalized_to_kw_per_m2() -> None:
    pv = make_pv_config()

    result_w = compute_pv_power_for_timestep(
        irradiance_input_value=1000.0,  # 1000 W/m²
        ambient_temperature_c=25.0,
        pv_config=pv,
        selected_capacity_kw=100.0,
    )

    assert result_w.irradiance_used_kw_per_m2 == pytest.approx(1.0)
    assert result_w.net_power_kw > 0.0


def test_compute_pv_power_from_resource_row() -> None:
    pv = make_pv_config()

    row = pd.Series(
        {
            "ghi": 800.0,
            "temperature_c": 30.0,
        }
    )

    result = compute_pv_power_from_resource_row(
        resource_row=row,
        pv_config=pv,
        selected_capacity_kw=100.0,
    )

    assert result.irradiance_used_kw_per_m2 == pytest.approx(0.8)
    assert result.ambient_temperature_c == pytest.approx(30.0)
    assert result.net_power_kw > 0.0


def test_measured_poa_is_not_transposed_again() -> None:
    pv = make_pv_config()
    row = pd.Series(
        {
            "timestamp": pd.Timestamp("2026-07-15 12:00:00"),
            "poa": 800.0,
            "ghi": 600.0,
            "temperature": 30.0,
        }
    )

    direct = compute_pv_power_for_timestep(
        irradiance_input_value=800.0,
        ambient_temperature_c=30.0,
        pv_config=pv,
        selected_capacity_kw=100.0,
    )
    from_row = compute_pv_power_from_resource_row(
        resource_row=row,
        pv_config=pv,
        selected_capacity_kw=100.0,
        latitude_deg=14.59,
        longitude_deg=76.67,
        timezone_offset_hours=5.5,
        time_step_hours=1.0 / 60.0,
    )

    assert from_row.irradiance_input_value == pytest.approx(800.0)
    assert from_row.net_power_kw == pytest.approx(direct.net_power_kw)


def test_simulate_pv_timeseries_returns_expected_shape_and_columns() -> None:
    pv = make_pv_config()

    df = pd.DataFrame(
        {
            "timestamp": pd.date_range("2025-01-01 00:00:00", periods=3, freq="h"),
            "ghi": [0.0, 500.0, 1000.0],
            "temperature_c": [20.0, 25.0, 30.0],
        }
    )

    out = simulate_pv_timeseries(
        resource_df=df,
        pv_config=pv,
        selected_capacity_kw=100.0,
    )

    expected_cols = {
        "timestamp",
        "irradiance_input_value",
        "irradiance_used_kw_per_m2",
        "ambient_temperature_c",
        "cell_temperature_c",
        "temperature_correction_factor",
        "pv_power_kw",
    }

    assert len(out) == 3
    assert expected_cols.issubset(set(out.columns))
    assert out.loc[0, "pv_power_kw"] == pytest.approx(0.0)
    assert out.loc[2, "pv_power_kw"] > out.loc[1, "pv_power_kw"]


def test_cell_temperature_uses_homer_efficiency_aware_balance() -> None:
    # A = (47-20)*1000/800 = 33.75, q = 0.13/0.9:
    # Tc = (35 + 33.75*(1 - q - 25*q*0.005)) / (1 - 33.75*q*0.005) = 64.8462524
    tc = compute_cell_temperature_c(
        ambient_temperature_c=35.0,
        irradiance_kw_per_m2=1.0,
        nominal_operating_cell_temp_c=47.0,
        efficiency_stc_pct=13.0,
        temperature_coefficient_pct_per_degC=-0.5,
    )

    assert tc == pytest.approx(64.8462524, abs=1e-6)


def test_cell_temperature_responds_to_module_efficiency() -> None:
    kwargs = dict(ambient_temperature_c=30.0, irradiance_kw_per_m2=1.0,
                  nominal_operating_cell_temp_c=47.0, temperature_coefficient_pct_per_degC=-0.5)

    assert (compute_cell_temperature_c(efficiency_stc_pct=21.0, **kwargs)
            < compute_cell_temperature_c(efficiency_stc_pct=13.0, **kwargs))


def test_homer_exported_noon_temperature_and_power() -> None:
    # HOMER Dhule export, 1 March 12:00: POA 1.051072 kW/m2, ambient 37.574 C,
    # cell 69.05231 C, PV output 2622.595 kW (4,000 kW, derating 0.8).
    pv = PVComponentConfig(
        capacity_kw_options=[4000.0],
        derating_factor=0.8,
        temperature=PVTemperatureSettings(
            enabled=True,
            temperature_coefficient_pct_per_degC=-0.5,
            nominal_operating_cell_temp_c=47.0,
            efficiency_stc_pct=13.0,
        ),
    )
    result = compute_pv_power_for_timestep(
        irradiance_input_value=1051.072,
        ambient_temperature_c=37.574,
        pv_config=pv,
        selected_capacity_kw=4000.0,
    )

    assert result.cell_temperature_c == pytest.approx(69.05231, abs=5e-5)
    assert result.net_power_kw == pytest.approx(2622.595, abs=5e-3)


def _timestep_g0_w_m2(ts: pd.Timestamp, lat: float, lon: float, tz: float) -> float:
    lat_r = math.radians(lat)
    dec_r = math.radians(pm._solar_declination_deg(ts.dayofyear))
    omega_r = math.radians(pm._solar_hour_angle_deg(ts, lon, tz, 1.0))
    return pm._integrated_g0_h_w_m2(
        lat_r, dec_r, pm._extraterrestrial_radiation_w_m2(ts.dayofyear), omega_r, 1.0
    )


def test_clearness_above_one_is_reset_to_homer_value() -> None:
    lat, lon, tz = 20.9042, 74.7749, 5.5
    ts = pd.Timestamp("2025-02-01 07:00")
    g0 = _timestep_g0_w_m2(ts, lat, lon, tz)
    poa = lambda ghi: pm.compute_poa_from_ghi(
        ghi_w_m2=ghi, timestamp=ts, latitude_deg=lat, longitude_deg=lon, slope_deg=21.0,
        surface_azimuth_D_and_B_deg=0.0, ground_reflectance_pct=20.0,
        timezone_offset_hours=tz, time_step_hours=1.0,
    )

    reset_poa = poa(pm.HOMER_KT_RESET_VALUE * g0)
    assert poa(1.01 * g0) == pytest.approx(reset_poa, rel=1e-12)
    assert poa(1.40 * g0) == pytest.approx(reset_poa, rel=1e-12)
    # kT exactly 1 is still physical and must not be reset.
    assert poa(1.0 * g0) > reset_poa


def test_homer_day_number_starts_at_zero() -> None:
    assert pm._homer_day_number(1) == 0
    assert pm._solar_declination_deg(1) == pytest.approx(
        23.45 * math.sin(math.radians(360.0 / 365.0 * 284))
    )
