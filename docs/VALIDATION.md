# Validation against HOMER Pro

Status: 9 October 2026. Reference: HOMER Pro 3.18.4 hourly and 1-minute exports of
the Dhule project — 4,000 kW fixed PV (21°, south), one Generic 1.5 MW turbine,
six Generic 1 MWh Li-ion strings (idealized model), 1,500 kW converter, grid at
₹9/kWh purchase and ₹2/kWh sale, constant 1,000 kW load, same weather as
`projects/dhule`.

Dated reports, benchmark data and the step-by-step PV experiment behind these
numbers are on the `validation-archive` branch.

## Agreement (60-minute)

| Quantity | HOMER Pro | This engine | Difference |
|---|---:|---:|---:|
| PV production (kWh/yr) | 5,719,416 | 5,716,991 | −0.04% (hourly RMSE 6.8 kW) |
| Wind production (kWh/yr) | 2,077,749 | 2,077,677 | −0.003% (hourly RMSE 0.01 kW) |
| Battery charge / discharge, DC | 1,842,092 / 1,659,591 | 1,842,083 / 1,659,582 | −0.001% |
| Battery SOC, hourly | — | — | RMSE 0.004 percentage points |
| Grid purchases / sales (kWh/yr) | 2,125,837 / 507,671 | 2,128,054 / 507,577 | +0.10% / −0.02% |
| Total NPC (₹) | 792,725,800 | 793,047,881 | +0.04% |
| LCOE (₹/kWh) | 5.35 | 5.35 | — |

At 1 minute, PV is within +0.04% of HOMER's 1-minute run, and the engine
reproduces HOMER's NPC increase from 60 to 1 minute (₹5.44 M, all grid energy).

## HOMER behaviour reproduced on purpose

Several of these are not in HOMER's published methodology. They were inferred
from its exports and are covered by tests; do not "correct" them back.

1. **Day number starts at 0.** HOMER evaluates declination and equation of time
   with 1 January = day 0 (`pv_model._homer_day_number`). Calendar day numbers
   put the sun up to 6.4° away from HOMER; with day 0 the worst daylight hour
   is 0.009°.
2. **Equation of time** uses HOMER's documented 3.82(…) formula. The earlier
   Spencer form was up to 29 minutes off; it only looked closer on annual PV
   because errors cancelled (hourly RMSE 85.9 kW vs 6.8 kW now).
3. **Cell temperature** uses HOMER's efficiency-aware NOCT balance (τα = 0.9).
4. **Clearness above 1** is replaced by kT = 0.75 (GHI = 0.75 × G0), triggered
   at exactly kT > 1 while the sun is above the horizon. The earlier optional
   0.82 clearness cap (not HOMER behaviour) was removed on 1 December 2026:
   it had been compensating for items 1–3, and PV matches HOMER without it.
5. **Sub-hourly steps hold hourly data flat** across the hour, as HOMER does.
   This is why both models produce less PV at 1 minute near sunrise.
6. **LCOE** divides annualized cost by load served **plus grid sales**. HOMER's
   5.35 ₹/kWh only reproduces with sales in the denominator.
7. **Battery** matches HOMER's idealized model only with no in-year capacity
   fade (replacement degradation limit 0%). Fade on is more realistic but adds
   about ₹1.2–1.5 M NPC on Dhule. Lifetime throughput is counted as internal
   discharge energy (Σ discharge_DC / η_discharge · Δt), per string.
8. **Wind** scales the power curve by the air-density ratio, like HOMER.
   `wind_model_v2` (IEC wind-speed correction) is +0.45% from HOMER and is not
   used.

## Known differences

- **Sunrise hours with the sun within about 1° of the horizon** (1–12 October,
  06:00 at Dhule): HOMER gives more panel irradiance than its documented method.
  About −1.9 MWh/yr; deliberately not forced to match.
- **Renewable fraction** formula: ours is renewable energy delivered to load ÷
  load; HOMER's is 1 − grid purchases ÷ (load + grid sales).

## Not yet validated

- Other PV configurations (tilt, azimuth, tracking — the tracking setting
  currently has no effect), other sites and latitudes, temperature effects off.
- 15-minute runs against HOMER, the advanced (kinetic) battery model,
  multi-year simulation and time-of-use tariffs.

## Open issues

- Feasibility gates do not reject SOC above 100%, negative stored energy,
  inverter output above rating or implausible PV/wind output if the electrical
  balance closes; a NaN NPC can still be selected.
- Battery replacement economics: life is floored at 1 year, reaching the
  degradation limit does not trigger a replacement, and calendar fade does not
  move replacement timing.
- The continuous (InSolare) optimizer can declare convergence on an infeasible
  design and widen caller bounds; it is hidden in the dashboard.
- `tests/test_homer_alignment.py::test_lcoe_denominator_excludes_grid_sales`
  asserts the opposite of HOMER's LCOE definition (item 6) and should be
  rewritten.
- Weather is a representative year of month-by-hour averages, which removes
  calm spells and storms.

`docs/HOMER_ALIGNMENT_AUDIT.md` is the June 2026 audit; where it disagrees with
this document, this document reflects the current code.

## Re-checking

```powershell
.venv\Scripts\python.exe -m pytest tests/test_pv_homer_regression.py   # PV vs HOMER, hourly and 1-minute
.venv\Scripts\python.exe scripts/check_battery_soc.py                   # battery energy-accounting invariants
.venv\Scripts\python.exe -m pytest                                      # 272 passed, 4 known failures
```

`check_battery_soc.py` exits 1 while one check fails: a full battery losing
capacity to fade has 10 kWh clipped without a recorded loss.
