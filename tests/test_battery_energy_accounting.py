from dataclasses import replace

import pandas as pd
import pytest

from core.components.config import ComponentsConfig
from core.optimization.design_point import DesignPoint
from core.simulation.simulator import HybridSystemSimulator, SimulationInputs


def simulate(soc, temperatures, dt, load=0., charge=0., reserve=0., calendar=0.):
    base = ComponentsConfig()
    config = replace(base,
        battery=replace(base.battery, enabled=True, initial_state_of_charge_pct=soc,
            nominal_capacity_kwh_per_string=1000., minimum_state_of_charge_pct=reserve,
            consider_temperature_effects=True, roundtrip_efficiency_pct=100.,
            replacement_degradation_limit_pct=20. if calendar else 0.,
            calendar_fade_pct_per_year=calendar, cycle_life_a=0., arrhenius_ea_ev=0.),
        pv=replace(base.pv, enabled=charge > 0., derating_factor=1.,
            temperature=replace(base.pv.temperature, enabled=False)),
        wind=replace(base.wind, enabled=False), grid=replace(base.grid, enabled=False),
        converter=replace(base.converter, inverter_efficiency_pct=100.))
    return HybridSystemSimulator(SimulationInputs(
        pd.DataFrame({'load_kw':[load]*len(temperatures)}),
        pd.DataFrame({'temperature':temperatures, 'poa':[1000.]*len(temperatures)}),
        config, DesignPoint(charge, 0, 1, 1000.), dt)).run()


@pytest.mark.parametrize('soc', [0., 2., 50., 100.])
def test_idle_temperature_recovery_preserves_energy(soc):
    result = simulate(soc, [40., 0., 0., 40.], 1.)
    for record in result.timestep_records:
        assert record.battery_stored_energy_kwh == pytest.approx(soc * 10.)
    assert result.timestep_records[-1].battery_temperature_unavailable_kwh == 0.


@pytest.mark.parametrize('soc,load,charge', [(100., 1000., 0.), (2., 0., 1000.), (50., 0., 1000.)])
def test_temperature_energy_limits_are_timestep_independent(soc, load, charge):
    hourly = simulate(soc, [0.]*4, 1., load, charge)
    quarter = simulate(soc, [0.]*16, .25, load, charge)
    assert hourly.timestep_records[-1].battery_stored_energy_kwh == pytest.approx(
        quarter.timestep_records[-1].battery_stored_energy_kwh)
    for result, dt in [(hourly, 1.), (quarter, .25)]:
        energy = soc * 10.
        for record in result.timestep_records:
            energy += (record.battery_charge_kw - record.battery_discharge_dc_kw) * dt
            assert record.battery_stored_energy_kwh == pytest.approx(energy)


def test_cold_reserve_is_released_on_warming():
    result = simulate(100., [0., 40.], 1., load=1000.)
    cold, warm = result.timestep_records
    assert cold.battery_stored_energy_kwh == pytest.approx(77.)
    assert cold.battery_temperature_unavailable_kwh == pytest.approx(77.)
    assert warm.battery_stored_energy_kwh == pytest.approx(0.)
    assert warm.battery_discharge_dc_kw == pytest.approx(77.)


def test_fade_adjustment_closes_energy_ledger():
    record = simulate(100., [40.], 1., calendar=1.5).timestep_records[0]
    assert record.battery_degradation_energy_adjustment_kwh > 0.
    assert record.battery_stored_energy_kwh + record.battery_degradation_energy_adjustment_kwh == pytest.approx(1000.)
