from dataclasses import replace

import pandas as pd
import pytest

from core.components.config import ComponentsConfig
from core.optimization.constraints import OptimizationConstraints, evaluate_candidate_constraints, _battery_additional_reserve_ac_kw
from core.optimization.design_point import DesignPoint
from core.simulation.results import SimulationResults, SimulationSummary, SimulationTimestepRecord
from core.simulation.simulator import HybridSystemSimulator, SimulationInputs
from core.load import resample_load_to_timestep
from core.resources import resample_resources_to_timestep


def record(**changes):
    values = dict(step_index=0, timestamp=None, load_kw=1., pv_kw=0., wind_kw=0.,
        renewable_kw=0., served_load_kw=1., excess_energy_kw=0., unmet_load_kw=0.,
        battery_charge_kw=0., battery_discharge_kw=0., battery_discharge_dc_kw=0.,
        battery_soc_pct=80., grid_import_kw=1., grid_export_kw=0., effective_capacity_kwh=1000.)
    return SimulationTimestepRecord(**(values | changes))


@pytest.mark.parametrize('supply,valid', [(1., True), (100., False), (float('nan'), False), (float('inf'), False), (-1., False)])
def test_invalid_balance_blocks_feasibility(supply, valid):
    results = SimulationResults([record(grid_import_kw=supply)], SimulationSummary(total_load_kwh=1.))
    evaluated = evaluate_candidate_constraints(constraints=OptimizationConstraints(enforce_operating_reserve=False),
        components=ComponentsConfig(), design=DesignPoint(0., 0, 0, 0.), simulation_results=results)
    assert evaluated.is_feasible is valid
    assert ('energy_balance_failed' in evaluated.failure_reasons) is (not valid)


@pytest.mark.parametrize('occupied,expected', [(100., 0.), (80., 20.), (0., 100.)])
def test_reserve_uses_remaining_shared_inverter_capacity(occupied, expected):
    base = ComponentsConfig()
    result = _battery_additional_reserve_ac_kw(
        record=record(inverter_output_ac_kw=occupied), battery_config=base.battery,
        converter_config=replace(base.converter, inverter_efficiency_pct=100.),
        design=DesignPoint(100., 0, 1, 100.), time_step_hours=1.)
    assert result == pytest.approx(expected)


def test_temperature_inaccessible_energy_cannot_supply_reserve():
    base = ComponentsConfig()
    result = _battery_additional_reserve_ac_kw(
        record=record(battery_soc_pct=7.7, battery_temperature_unavailable_kwh=77.),
        battery_config=replace(base.battery, minimum_state_of_charge_pct=0.),
        converter_config=base.converter, design=DesignPoint(0., 0, 1, 100.))
    assert result == 0.


@pytest.mark.parametrize('source,target,count', [(15, 60, 8), (60, 15, 4), (15, 20, 8)])
def test_interval_resampling_preserves_integrals(source, target, count):
    stamps = pd.date_range('2025-01-01 00:15', periods=count, freq=f'{source}min')
    values = [0., 1000., 1000., 1000.] * (count // 4)
    load = pd.DataFrame(dict(timestamp=stamps, load_kw=values))
    resources = pd.DataFrame(dict(timestamp=stamps, ghi=values, ws50m=5., temperature=25.))
    load_out = resample_load_to_timestep(load, target)
    resource_out = resample_resources_to_timestep(resources, target)
    expected = sum(values) * source / 60.
    assert load_out.load_kw.sum() * target / 60. == pytest.approx(expected)
    assert resource_out.ghi.sum() * target / 60. == pytest.approx(expected)
    assert len(load_out) * target == count * source


def test_incomplete_target_interval_is_rejected():
    frame = pd.DataFrame(dict(timestamp=pd.date_range('2025-01-01', periods=3, freq='15min'), load_kw=100.))
    with pytest.raises(ValueError, match='complete target intervals'):
        resample_load_to_timestep(frame, 60)


def test_direct_simulation_rejects_incorrect_timestep():
    stamps = pd.date_range('2025-01-01', periods=4, freq='15min')
    inputs = SimulationInputs(pd.DataFrame(dict(timestamp=stamps, load_kw=100.)),
        pd.DataFrame(dict(timestamp=stamps, ghi=0., ws50m=0., temperature=25.)),
        ComponentsConfig(), DesignPoint(0., 0, 0, 0.), time_step_hours=1.)
    with pytest.raises(ValueError, match='timestamp spacing'):
        HybridSystemSimulator(inputs).run()
