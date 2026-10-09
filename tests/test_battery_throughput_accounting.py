"""Internal-discharge lifetime throughput: physics, calibration and economics."""
from dataclasses import replace
from math import sqrt

import pandas as pd
import pytest

from core.components.config import ComponentsConfig
from core.economics.evaluator import _battery_lifetime_years
from core.optimization.design_point import DesignPoint
from core.simulation.battery_soc import BatteryState, apply_capacity_fade, update_battery_state
from core.simulation.results import SimulationResults, SimulationSummary
from core.simulation.simulator import HybridSystemSimulator, SimulationInputs


@pytest.mark.parametrize('dt', [1., .25, 1/60])
@pytest.mark.parametrize('rte', [81., 90., 100.])
def test_battery_step_counts_actual_withdrawal_not_charge(dt, rte):
    eta = sqrt(rte / 100)
    soc = 50.
    q = 0.
    n = round(1 / dt)
    for step in range(2*n):
        charging = step < n
        r = update_battery_state(current_soc_pct=soc,
            surplus_kw=100. if charging else 0., deficit_kw=0. if charging else 100.*rte/100.,
            battery_enabled=True, quantity_strings=1, effective_capacity_kwh=1000.,
            nominal_voltage_v=600., max_charge_current_a=1670., max_discharge_current_a=5000.,
            minimum_soc_pct=20., roundtrip_efficiency_pct=rte, time_step_hours=dt)
        previous_energy = 1000*soc/100
        if charging:
            assert r.throughput_kwh_this_step == 0.
        else:
            assert r.throughput_kwh_this_step == pytest.approx(previous_energy-r.stored_energy_kwh)
        q += r.throughput_kwh_this_step
        soc = r.new_soc_pct
    assert soc == pytest.approx(50.)
    assert q == pytest.approx(100.*eta)


class PrescribedPV(HybridSystemSimulator):
    def _get_pv_kw(self, resource_df, step_index, components):
        return float(resource_df.iloc[step_index]['test_pv_kw'])


def cycle_simulation(dt, strings=1, fade_limit=0.):
    base = ComponentsConfig()
    comp = replace(base,
        battery=replace(base.battery, enabled=True, initial_state_of_charge_pct=50.,
            minimum_state_of_charge_pct=20., nominal_capacity_kwh_per_string=1000.,
            roundtrip_efficiency_pct=90., throughput_kwh=3000000., lifetime_years=15,
            replacement_degradation_limit_pct=fade_limit, cycle_life_a=0.,
            calendar_fade_pct_per_year=0., consider_temperature_effects=False, arrhenius_ea_ev=0.),
        wind=replace(base.wind, enabled=False), grid=replace(base.grid, enabled=False),
        converter=replace(base.converter, enabled=True, inverter_efficiency_pct=95.))
    n = round(1/dt)
    design = DesignPoint(1000.*strings, 0, strings, 1000.*strings)
    inputs = SimulationInputs(
        load_df=pd.DataFrame(dict(load_kw=[0.]*n+[85.5*strings]*n)),
        resource_df=pd.DataFrame(dict(test_pv_kw=[100.*strings]*n+[0.]*n, temperature=25.)),
        components=comp, design=design, time_step_hours=dt)
    return PrescribedPV(inputs).run(), comp, design


@pytest.mark.parametrize('dt', [1., .25, 1/60])
def test_controller_summary_and_states_share_one_basis(dt):
    result, _, _ = cycle_simulation(dt)
    f = result.to_dataframe()
    n = round(1/dt)
    assert f.battery_internal_discharge_kwh.iloc[:n].sum() == 0.
    assert f.battery_internal_discharge_kwh.sum() == pytest.approx(100*sqrt(.9))
    assert result.summary.total_battery_throughput_kwh == pytest.approx(100*sqrt(.9))
    assert result.summary.battery_throughput_basis == 'internal_discharge_energy'
    assert result.summary.total_battery_charge_kwh == pytest.approx(100.)
    assert result.summary.total_battery_discharge_dc_kwh == pytest.approx(90.)
    assert result.summary.total_battery_discharge_kwh == pytest.approx(85.5)
    assert f.battery_stored_energy_kwh.iloc[n-1] == pytest.approx(500+100*sqrt(.9))
    assert f.battery_stored_energy_kwh.iloc[-1] == pytest.approx(500.)
    assert result.summary.final_soh_pct == 100.


@pytest.mark.parametrize('strings', [1, 6])
def test_runtime_aging_calibration_matches_reported_usage_fraction(strings):
    result, comp, _ = cycle_simulation(.25, strings, fade_limit=20.)
    q = result.summary.total_battery_throughput_kwh
    expected_fade = 20*q/(strings*comp.battery.throughput_kwh)
    assert result.summary.final_soh_pct == pytest.approx(100-expected_fade)


@pytest.mark.parametrize('fraction,expected_soh', [(0., 100.), (.1, 98.), (1., 80.)])
def test_lifetime_allowance_reaches_configured_eol_once(fraction, expected_soh):
    capacity, allowance, limit = 1000., 3000000., 20.
    result = apply_capacity_fade(
        battery_state=BatteryState(50., capacity, cumulative_throughput_kwh=allowance*fraction),
        nominal_capacity_kwh=capacity, end_of_life_soh_pct=80.,
        capacity_fade_pct_per_efc=limit/(allowance/capacity))
    assert result.soh_pct == pytest.approx(expected_soh)


@pytest.mark.parametrize('strings', [1, 6])
@pytest.mark.parametrize('years_of_use,expected_life', [(10., 10.), (20., 15.)])
def test_lifetime_allowance_and_annual_counter_have_same_bank_basis(strings, years_of_use, expected_life):
    base=ComponentsConfig()
    comp=replace(base,battery=replace(base.battery,throughput_kwh=3000000.,lifetime_years=15))
    results=SimulationResults(summary=SimulationSummary(total_battery_throughput_kwh=strings*3000000/years_of_use))
    assert _battery_lifetime_years(comp,DesignPoint(0.,0,strings,1500.),results)==pytest.approx(expected_life)


def test_noncycling_capacity_adjustment_does_not_consume_throughput():
    original=BatteryState(100.,1000.,cumulative_throughput_kwh=123.)
    result=apply_capacity_fade(battery_state=original,nominal_capacity_kwh=1000.,
        end_of_life_soh_pct=80.,cumulative_calendar_fade_pct=3.,dod_fade_pct=4.)
    assert result.soh_pct==96.
    assert result.stored_energy_kwh==960.
    assert result.cumulative_throughput_kwh==123.
