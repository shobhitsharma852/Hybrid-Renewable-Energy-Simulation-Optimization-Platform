from dataclasses import replace
from math import sqrt

import pytest

from core.components.config import ComponentsConfig
from core.controller.engine import run_controller_step
from core.simulation.battery_soc import BatteryState


@pytest.mark.parametrize('pv,wind,strings,soc,dt,rect_eff,converter_kw,rte', [
    (100., 100., 1, 0., 1., 100., 1000., 100.),
    (60., 100., 1, 0., 1., 80., 1000., 90.),
    (150., 150., 2, 0., .25, 95., 1000., 90.),
    (4., 100., 1, 99., 1., 80., 1000., 90.),
    (10., 100., 1, 0., 1., 80., 20., 90.),
    (100., 0., 1, 0., 1., 95., 1000., 90.),
    (0., 100., 1, 0., 1., 95., 1000., 90.),
    (100., 100., 1, 100., 1., 95., 1000., 90.),
    (100., 100., 0, 0., 1., 95., 1000., 90.),
])
def test_sources_share_terminal_charge_allowance(pv, wind, strings, soc, dt, rect_eff, converter_kw, rte):
    base = ComponentsConfig()
    capacity = 1000. * strings
    initial_energy = capacity * soc / 100.
    eta = sqrt(rte / 100.)
    limit = min(100. * strings, (capacity - initial_energy) / (eta * dt))
    pv_charge = min(pv, limit)
    wind_charge = min(wind * rect_eff / 100., converter_kw * rect_eff / 100., limit - pv_charge)
    expected = pv_charge + wind_charge
    result = run_controller_step(
        load_kw=0., pv_kw=pv, wind_kw=wind,
        battery_state=BatteryState(soc_pct=soc, effective_capacity_kwh=capacity),
        battery_config=replace(base.battery, enabled=True,
            nominal_voltage_v=1000., max_charge_current_a=100.,
            minimum_state_of_charge_pct=0., roundtrip_efficiency_pct=rte),
        converter_config=replace(base.converter, enabled=True,
            rectifier_relative_capacity_pct=100., rectifier_efficiency_pct=rect_eff),
        grid_config=replace(base.grid, enabled=False), selected_battery_quantity=strings,
        selected_converter_capacity_kw=converter_kw, time_step_hours=dt)
    assert result.battery_charge_kw == pytest.approx(expected)
    assert result.rectifier_output_dc_kw == pytest.approx(wind_charge)
    assert result.rectifier_input_ac_kw == pytest.approx(wind_charge / (rect_eff / 100.))
    assert result.rectifier_loss_kw == pytest.approx(result.rectifier_input_ac_kw - wind_charge)
    assert result.updated_battery_state.stored_energy_kwh == pytest.approx(initial_energy + expected * eta * dt)
    assert result.updated_battery_state.cumulative_throughput_kwh == 0.  # Charging is not discharge throughput.
    assert result.battery_discharge_dc_kw == 0.
