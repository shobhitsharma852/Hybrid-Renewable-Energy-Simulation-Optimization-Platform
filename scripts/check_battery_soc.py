"""Diagnostic verification of the current battery implementation; no core edits.

Run: .venv/Scripts/python.exe scripts/check_battery_soc.py
FAIL denotes a violated physical invariant, not an expected test success.
The independent reference is an analytical energy balance, not HOMER execution.
"""
from dataclasses import replace
from pathlib import Path
import hashlib
import json
import math
import sys
import argparse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import pandas as pd
from core.components.config import ComponentsConfig
from core.optimization.design_point import DesignPoint
from core.simulation.battery_soc import BatteryState, apply_capacity_fade, update_battery_state
from core.simulation.simulator import HybridSystemSimulator, SimulationInputs
from core.controller.engine import run_controller_step

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--output', type=Path, default=ROOT / 'docs/benchmarks/battery_soc_check')
OUT = parser.parse_args().output
OUT.mkdir(parents=True, exist_ok=True)
checks = []


def check(name, actual, expected, unit='kWh', tol=1e-8):
    checks.append(dict(case=name, actual=float(actual), expected=float(expected),
                       unit=unit, tolerance=tol,
                       status='PASS' if math.isclose(actual, expected, abs_tol=tol, rel_tol=0) else 'FAIL'))


BASE_STEP = dict(current_soc_pct=50., surplus_kw=0., deficit_kw=0.,
    battery_enabled=True, quantity_strings=1, effective_capacity_kwh=1000.,
    nominal_voltage_v=600., max_charge_current_a=1670., max_discharge_current_a=5000.,
    minimum_soc_pct=20., roundtrip_efficiency_pct=90., time_step_hours=1.)


def step(**kwargs):
    return update_battery_state(**(BASE_STEP | kwargs))


eta = math.sqrt(.9)
check('idle_constant_capacity', step().stored_energy_kwh, 500.)
check('charge_100kW_1h', step(surplus_kw=100.).stored_energy_kwh, 500.+100.*eta)
check('discharge_100kW_1h', step(deficit_kw=100.).stored_energy_kwh, 500.-100./eta)
check('charge_headroom_limit', step(current_soc_pct=99., surplus_kw=100.).battery_charge_kw, 10./eta, 'kW')
check('discharge_reserve_limit', step(current_soc_pct=21., deficit_kw=100.).battery_discharge_kw, 10.*eta, 'kW')
check('charge_current_limit', step(current_soc_pct=0., minimum_soc_pct=0., surplus_kw=5000., time_step_hours=.1).battery_charge_kw, 1002., 'kW')
check('discharge_current_limit', step(current_soc_pct=100., deficit_kw=5000., time_step_hours=.1).battery_discharge_kw, 3000., 'kW')
check('below_reserve_idle_conserves_energy', step(current_soc_pct=10.).stored_energy_kwh, 100.)
for mode in ['charge', 'discharge']:
    soc = 50.
    for _ in range(4):
        r = step(current_soc_pct=soc, time_step_hours=.25,
                 **({'surplus_kw':100.} if mode == 'charge' else {'deficit_kw':100.}))
        soc = r.new_soc_pct
    hourly = step(**({'surplus_kw':100.} if mode == 'charge' else {'deficit_kw':100.}))
    check(mode+'_hourly_vs_15min', soc, hourly.new_soc_pct, 'SOC percentage points')

charged = step(surplus_kw=100.)
discharged = step(current_soc_pct=charged.new_soc_pct, deficit_kw=90.)
check('90pct_roundtrip_returns_initial_energy', discharged.stored_energy_kwh, 500.)

for soc in [50., 100.]:
    faded = apply_capacity_fade(battery_state=BatteryState(soc_pct=soc, effective_capacity_kwh=1000.),
        nominal_capacity_kwh=1000., end_of_life_soh_pct=80., cumulative_calendar_fade_pct=1.)
    check(f'fade_1pct_energy_accounting_start_soc_{soc:g}',
          faded.soc_pct/100.*faded.effective_capacity_kwh, soc*10.)


def simulate(name, temperatures, dt, mode='idle', thermal=True, calendar=0.):
    base = ComponentsConfig()
    battery = replace(base.battery, enabled=True, nominal_capacity_kwh_per_string=1000.,
        nominal_voltage_v=600., max_charge_current_a=1670., max_discharge_current_a=5000.,
        initial_state_of_charge_pct=50., minimum_state_of_charge_pct=0.,
        replacement_degradation_limit_pct=20. if calendar else 0., calendar_fade_pct_per_year=calendar,
        cycle_life_a=0., arrhenius_ea_ev=0., consider_temperature_effects=thermal,
        roundtrip_efficiency_pct=90.)
    config = replace(base, battery=battery, wind=replace(base.wind, enabled=False),
        pv=replace(base.pv, enabled=mode == 'charge', derating_factor=1.,
            temperature=replace(base.pv.temperature, enabled=False)),
        converter=replace(base.converter, inverter_efficiency_pct=100., rectifier_efficiency_pct=100.),
        grid=replace(base.grid, enabled=False))
    n = len(temperatures)
    result = HybridSystemSimulator(SimulationInputs(
        pd.DataFrame({'load_kw':[10. if mode == 'discharge' else 0.]*n}),
        pd.DataFrame({'temperature':temperatures, 'poa':[1000. if mode == 'charge' else 0.]*n}),
        config, DesignPoint(10. if mode == 'charge' else 0., 0, 1, 100.), dt)).run()
    expected_energy = 500.
    rows = []
    for i, r in enumerate(result.timestep_records):
        expected_energy += (eta*r.battery_charge_kw-r.battery_discharge_dc_kw/eta)*dt
        actual = r.effective_capacity_kwh*r.battery_soc_pct/100.
        rows.append(dict(step=i, elapsed_hours=(i+1)*dt, temperature_c=temperatures[i],
            charge_dc_kw=r.battery_charge_kw, discharge_dc_kw=r.battery_discharge_dc_kw,
            soc_pct=r.battery_soc_pct, soh_pct=r.soh_pct, capacity_kwh=r.effective_capacity_kwh,
            stored_energy_kwh=actual, flow_accounted_energy_kwh=expected_energy,
            unexplained_energy_change_kwh=actual-expected_energy))
    pd.DataFrame(rows).to_csv(OUT/(name+'.csv'), index=False)
    check(name+'_energy_balance', rows[-1]['stored_energy_kwh'], expected_energy)
    return rows[-1]

simulate('idle_thermal_off_24h', [25.]*24, 1., thermal=False)
for temp in [0., 25., 40.]:
    h = simulate(f'idle_{temp:g}C_hourly', [temp]*24, 1.)
    q = simulate(f'idle_{temp:g}C_15min', [temp]*96, .25)
    check(f'idle_{temp:g}C_timestep_invariance', q['stored_energy_kwh'], h['stored_energy_kwh'])
simulate('idle_cooling_recovery', [25.]*4+[0.]*4+[25.]*4, 1.)
for mode in ['charge', 'discharge']:
    for temp in [0., 25., 40.]:
        h = simulate(f'{mode}_{temp:g}C', [temp]*4, 1., mode=mode)
        q = simulate(f'{mode}_{temp:g}C_15min', [temp]*16, .25, mode=mode)
        check(f'{mode}_{temp:g}C_timestep_invariance', q['stored_energy_kwh'], h['stored_energy_kwh'])
h = simulate('calendar_hourly', [25.]*24, 1., thermal=False, calendar=1.5)
q = simulate('calendar_15min', [25.]*96, .25, thermal=False, calendar=1.5)
check('calendar_soh_timestep_invariance', q['soh_pct'], h['soh_pct'], 'SOH percentage points')
check('calendar_soh_analytical', h['soh_pct'], 100.-1.5*24./8760., 'SOH percentage points')

# Both sources share one physical battery charge-current ceiling.
base = ComponentsConfig()
battery = replace(base.battery, enabled=True, nominal_capacity_kwh_per_string=1000.,
    nominal_voltage_v=1000., max_charge_current_a=100., minimum_state_of_charge_pct=0.,
    roundtrip_efficiency_pct=100.)
r = run_controller_step(load_kw=0., pv_kw=100., wind_kw=100.,
    battery_state=BatteryState(soc_pct=0., effective_capacity_kwh=1000.),
    battery_config=battery, converter_config=replace(base.converter, rectifier_efficiency_pct=100.),
    grid_config=replace(base.grid, enabled=False), selected_battery_quantity=1,
    selected_converter_capacity_kw=1000., time_step_hours=1.)
check('combined_pv_wind_charge_ceiling', max(0., r.battery_charge_kw-100.), 0., 'kW excess')

sources = ['core/simulation/battery_soc.py', 'core/simulation/simulator.py', 'core/simulation/dispatch.py']
report = dict(reference='Analytical energy balance; not a HOMER or hardware comparison',
    source_sha256={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in sources},
    checks=checks, passed=sum(c['status']=='PASS' for c in checks), failed=sum(c['status']=='FAIL' for c in checks))
(OUT/'results.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
pd.DataFrame(checks).to_csv(OUT/'checks.csv', index=False)
print(json.dumps(report, indent=2))
sys.exit(1 if report['failed'] else 0)
