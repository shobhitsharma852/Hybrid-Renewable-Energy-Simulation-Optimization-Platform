# Future updates

A running list of known gaps, settings that do nothing yet, and planned features.
Nothing here is implemented. Each item says what is wrong, why it matters, and
where in the code it lives. Tick items off (or delete them) as they are done.

Last reviewed: 1 December 2026. Completed work is recorded in `docs/CHANGELOG.md`.

Legend for **Affects**: NPC = changes the total cost result; Generation = changes
PV or wind energy; Display = only what the user sees or is told.

---

## 1. Fix first: correctness of the chosen design

### 1.1 Physical self-checks after each simulation (safety net — medium priority)
- **What it is:** not a HOMER feature. HOMER's feasibility uses its Constraints
  (capacity shortage, renewable fraction, operating reserve), which we already
  have; HOMER's engine enforces physical limits inside the simulation, and so
  does ours (dispatch limits SOC to 0–100% and caps converter flows).
- **Gap:** after a simulation nothing re-checks the physics, so a future bug or an
  unusual input could produce a physically impossible design that still passes
  (feasible = capacity shortage + renewable fraction + energy balance only:
  `core/optimization/constraints.py:292`, `core/optimization/optimizer.py:381`).
  No such case has been seen in current results.
- **To build:** mark a design infeasible, with a reason, if SOC leaves 0–100%,
  stored energy goes negative, inverter/rectifier output exceeds rating, PV/wind
  output exceeds installed capacity, or NPC is not a valid number. Current
  designs should all still pass.
- **Affects:** protects the chosen design; no change to current results.

### 1.1a Minimum battery autonomy constraint (HOMER has it)
- HOMER Pro offers a minimum battery autonomy constraint; we don't. Mainly
  relevant for off-grid designs. Add alongside the existing constraints in
  `core/optimization/constraints.py`.

### 1.2 Battery replacement economics are simplified
- **Problem:** Battery life is floored at 1 year; reaching the degradation limit does
  not trigger a replacement; calendar fade does not move replacement timing.
- **Affects:** NPC (replacement cost) whenever batteries wear out within the project life.
- **Where:** `core/simulation/battery_soc.py`, `core/economics/`.

### 1.3 Battery capacity fade vs HOMER
- **Problem:** With fade on, NPC is about ₹1.2–1.5 M above HOMER on Dhule (HOMER's
  idealized battery has no in-year fade). `scripts/check_battery_soc.py` also shows
  a full battery losing capacity to fade has ~10 kWh clipped with no recorded loss.
- **Affects:** NPC, battery/grid energy.

---

## 2. Settings that exist on screen but do nothing

These are saved to the project but never read by the calculation. Short term: hide
them or label "Not available yet". Long term: build them properly (sections 3–4).

**Done (1 December 2026):** PV MPPT box and the single/dual-axis tracking choices
are hidden behind switches in `dashboard/ui/feature_flags.py`
(`SHOW_PV_MPPT_UI`, `SHOW_PV_TRACKING_OPTIONS`, both False). Nothing was deleted;
while hidden, saving writes the MPPT defaults and `no_tracking`. Set a switch to
True to bring the option back once the feature is built.

**Removed (1 December 2026):** the optional PV clearness-index cap
(`use_clearness_index_cap`, `kt_max` = 0.82). It was a workaround for PV coming
out above HOMER; the real causes were found and fixed (see `docs/VALIDATION.md`,
items 1–4). Old project files with these keys still load. The clearness-index
display on the Resources page is kept as a weather-data check.

| Setting | Page | What happens now | Where |
|---|---|---|---|
| PV **Tracking system** (single / dual axis) | Components → PV → Orientation | Same result as fixed panels. Real tracking adds ~15–35% energy, so tracking projects are under-predicted. | `core/components/pv.py:82`, not used in `core/simulation/pv_model.py` |
| PV **"Enable Orientation Model"** tick box | Components → PV → Orientation | Tilt, azimuth and reflectance are always applied, ticked or not. Remove the box. | `PVOrientationSettings.enabled`, `core/components/pv.py` |
| PV **MPPT** (all fields: enable, lifetime, sizing mode, capacity, efficiency, efficiency table) | Components → PV → MPPT | No efficiency loss, no clipping, no cost in NPC, not in search. If a user enters MPPT cost, NPC is too low with no warning. | `PVMPPTSettings`, `core/components/pv.py:33` |
| PV **Bus (AC/DC)** | Components → PV | Saved, never used. | `core/components/pv.py:165` |
| Wind **Bus (AC/DC)** | Components → Wind | Saved, never used. | `core/components/wind.py:148` |
| ~~Wind **Maintenance** tick box~~ | — | **Removed 1 December 2026** (an unused on/off flag). Downtime → Availability loss %; routine cost → O&M per turbine. See 6.4 for the replacement idea. | — |
| Wind **Rated capacity (kW)** | Components → Wind | Output comes only from the power curve. Typing 2,000 kW with a 1.5 MW curve still gives 1.5 MW. Make it information-only, or check it against the curve's peak. | `core/components/wind.py:126` |
| ~~Battery **String Size**~~ | — | **Removed 1 December 2026** (no effect; capacity is entered per string). | — |
| Grid **Enable Net Metering** | Components → Grid | No effect (tested). Sales are always paid at the sellback price; no monthly/annual netting at the retail price. **Left visible by decision (1 Dec 2026)**; see 6.5. | `core/components/grid.py:106` |
| Grid **CO₂ Emissions (g/kWh)** | Components → Grid | No effect and not reported anywhere (tested). **Left visible by decision (1 Dec 2026)**; see 6.6. | `core/components/grid.py:113` |
| ~~Converter **Parallel with AC Generator**~~ | — | **Removed 1 December 2026** (no generator in the model). Re-add only if a generator component is built. | — |
| **InSolare Optimizer** (continuous search) | Optimization | Already hidden. Can declare convergence on an infeasible design and widen the user's bounds. | `core/optimization/insolare_optimizer.py`, `dashboard/pages/05_Optimization.py:226` |

---

## 3. PV / solar features

### 3.1 POA (plane-of-array) upload
- **Today:** The engine already uses a `poa`, `poa_irradiance` or `poa_kw_m2` column
  directly if present (`core/simulation/pv_model.py`, `compute_pv_power_from_resource_row`).
  But the dashboard upload (`dashboard/pages/03_Resources.py`, `_solar_upload_section`)
  only keeps GHI and temperature, so a POA column is thrown away. The only route is
  editing `inputs/resources.csv` by hand (and GHI is still required by
  `core/resources.py:43`).
- **Risk now:** A user with only POA data may pick it as the "GHI column"; the model
  then tilts it a second time — wrong result, no warning.
- **To build:**
  1. Optional "POA column" dropdown on the upload tab.
  2. Keep and save the column.
  3. Help text: "If your sensor is tilted, select it as POA, not GHI."
  4. Check that the POA sensor's tilt/azimuth matches the PV settings.
- **Affects:** Generation, NPC (when real plant / SCADA data is used).

### 3.2 Message when POA overrides tilt
- **Problem:** When the weather file has measured POA, tilt, azimuth and ground
  reflectance are (correctly) skipped, but the user is not told. Changing tilt then
  shows no effect and looks like a bug.
- **To build:** Note on the PV page: "Measured POA in use — tilt, azimuth and ground
  reflectance are not applied."
- **Affects:** Display.

### 3.3 Show the calculated POA in results
- **Today:** POA is calculated every time step (Erbs + HDKR, matched to HOMER through PV
  output: −0.04% annual, 6.8 kW hourly RMSE at Dhule) but is not saved or shown.
- **To build:** Add a POA column to the timestep results and the Results page.
- **Why:** Compare with a real plant's POA sensor, show tilt gain over GHI, compare
  directly with HOMER's POA export.
- **Affects:** Display (and validation).

### 3.4 PV tracking (real implementation)
- Single-axis and dual-axis tracking geometry in `core/simulation/pv_model.py`, plus a
  HOMER test case with tracking to validate it.
- **Affects:** Generation, NPC.

### 3.5 MPPT (real implementation)
- For DC-coupled systems: MPPT efficiency loss, output clipping at MPPT size, capital /
  replacement / O&M in NPC, MPPT sizes in the search space. Needs a HOMER test case.
- **Affects:** Generation, NPC.

### 3.5a PV AC/DC bus routing (make the Bus setting real)
- **Today:** PV is always routed as DC (through the shared converter to load/grid,
  directly into the battery), whatever the Bus setting says. The setting was a
  placeholder; the dispatch was built for HOMER's standard layout first.
- **To build:** pass the PV bus into `run_dispatch_step`
  (`core/simulation/dispatch.py`) and treat generation as an AC pool and a DC pool.
  AC-coupled PV: serves load/grid without the shared converter; reaches the battery
  only through the rectifier; its own inverter loss goes in the derating factor and
  its cost in PV cost per kW. DC (default) must give identical results.
- **Effort:** about 1 day + tests, plus one HOMER run with PV on AC to check.
- **Affects:** Generation, NPC (AC-coupled projects only).

### 3.5b PV "Enable Orientation Model" → "Irradiance source" choice
- Replace the unused tick box with a choice: *Calculated from GHI* (tilt applied,
  default) or *Measured POA from the weather file* (tilt greyed out with a note;
  only offered when the file has a POA column). Ties in with 3.1 and 3.2.
- **Effort:** 3–4 hours. **Affects:** Display.

### 3.6 Other PV configurations not yet validated against HOMER
- Other tilts and azimuths (only 21° south at Dhule is validated), other latitudes,
  temperature effects off.
- Known small difference: sunrise hours with the sun within ~1° of the horizon
  (about −1.9 MWh/yr at Dhule).

---

## 4. Wind features

### 4.1 Wind shear exponent is fixed at 0.14
- **Problem:** Not editable. Real sites range from about 0.10 (open, flat) to 0.25
  (rough terrain). At an 80 m hub this alone can move wind output by several percent.
  HOMER lets the user set it.
- **Where:** `DEFAULT_WIND_SHEAR_EXPONENT`, `core/simulation/wind_model.py:8`;
  passed in `core/simulation/simulator.py:472`.
- **Affects:** Generation, NPC.

### 4.2 Measured wind upload: height handled, but gaps and shear are not
- **Correction (1 December 2026):** the wind upload *does* ask for the anemometer
  height (default 10 m) and converts the data to 50 m, so mast data at other heights
  is handled. The model then converts 50 m → hub height. Both steps use the fixed
  α = 0.14 (see 4.1).
- **Remaining problems in the upload** (`_wind_upload_section`,
  `dashboard/pages/03_Resources.py`):
  - Missing hours are filled with **0 m/s** (treated as calm), which lowers wind energy.
  - If the uploaded timestamps don't overlap the existing data, **every hour is set to
    the mean wind speed** — a constant wind gives very wrong energy (power curve is
    non-linear).
  - Sub-hourly data is averaged to hourly before use, which removes gusts and
    slightly changes energy for the same reason.
  - Solar data must be loaded first.
- **Affects:** Generation, NPC (only when measured wind data is uploaded).

### 4.2a Power curve without a cut-out point
- Above the last point of the curve the model holds the last power value. The
  default and project curves end with a 0 kW point at 25 m/s, so cut-out works.
  A user-entered curve that ends at full power would never cut out (HOMER gives 0
  beyond the curve). Add a validation warning.
- **Where:** `_interpolate_power_from_curve`, `core/simulation/wind_model.py`.

### 4.2b Wind switches that are saved but not used
- `losses.enabled` and `power_curve.enabled` are never read: losses are always
  applied and the curve is always used. (Bus and rated capacity are in section 2;
  the maintenance flag was removed.)

### 4.2c Operating reserve percentages are fixed in code
- Load 10%, solar 80%, wind 50% (HOMER's defaults) in
  `core/optimization/constraints.py` (`build_default_constraints_for_project`). Not
  shown or editable in the dashboard, and not stored per project.
- **Affects:** feasibility of designs (mainly off-grid or grid-limited cases).

### 4.3 Site altitude / air density
- **What exists:** a temperature-based density correction ("Consider temperature
  effects" on the Wind page): ρ = 1.225 × 288.15 / (T + 273.15), power curve scaled
  by ρ / 1.225 (`core/simulation/simulator.py:455`). It assumes sea-level pressure.
- **Validated (1 December 2026):** Dhule wind with it ON = 2,077,677 kWh vs HOMER
  2,077,749 (−0.003%); OFF = 2,169,270 (+4.4%). So HOMER's Dhule run used the
  same temperature correction at (effectively) sea-level altitude.
- **Missing:** the altitude (pressure) part. No elevation input exists. Effect on
  wind power: about −2.5% at 215 m, −6% at 500 m, −11% at 1,000 m — our wind is
  too high at elevated sites.
- **To build:** `site_elevation_m` project input; multiply the existing density by
  the pressure ratio (1 − 0.0065·z / 288.15)^5.256. Use the pressure-only exponent
  5.256, **not** HOMER's altitude-only 4.2561 (that one also assumes temperature
  falls with height, which would double-count our measured temperature). z = 0
  reproduces current results exactly.
- **Where:** project settings (`core/project.py`), `simulator.py` wind density,
  `_compute_air_density_correction_factor` in `core/simulation/wind_model.py`.
- **Affects:** Generation, NPC.

### 4.4 Wind model v2 (IEC correction)
- Lives in `core/simulation/wind_model_v2/` (not committed). It is +0.45% from HOMER,
  worse than the current model, so it is not used. Keep for reference or delete.

---

## 5. Resources / weather

### 5.1 Scaled annual average (ground-truth calibration)
- Like HOMER's "Scaled Annual Average": user enters a measured annual average and the
  NASA series is scaled to it, keeping its shape.
  - Solar: GHI multiplier = measured / NASA average.
  - Wind: speed multiplier.
  - Temperature: additive offset (°C can be negative).
- **Where:** new `scale_resources()` in `core/resources.py`; inputs on
  `dashboard/pages/03_Resources.py`.
- **Affects:** Generation, NPC.

### 5.1a Relabel the clearness-index display on the Resources page
- The saved `g0_w_m2` / `clearness_index` columns are display-only now (the PV model
  computes its own kT every step). Rename the section "Weather data check
  (clearness index)" and replace the leftover "Hours Kt > 0.82" with "Hours Kt > 1
  (impossible, reset by model)". About 15 minutes. **Affects:** Display.
- **Where:** `dashboard/pages/03_Resources.py` (around line 803).

### 5.2 Data quality checks for uploaded weather data
- Measured (SCADA) data can contain sensor spikes, night-time irradiance, stuck
  values and gaps. Add checks on upload that flag GHI above the extraterrestrial
  limit (kT > 1), sunlight at night, flat lines and gaps, and let the user decide —
  instead of a blanket clearness cap, which also cut genuine clear-sky hours.
- **Where:** `dashboard/pages/03_Resources.py` upload sections; `core/resources.py`.

### 5.3 Averaged weather year — large effect on WIND energy (high priority)
- **Problem:** multi-year weather files are collapsed into one year where every day
  of a month is identical (the average for each month × hour)
  (`_to_simulation_year`, `core/simulation/run_project_simulation.py`). The mean wind
  speed is unchanged, but the ups and downs are lost, and turbine power is strongly
  non-linear in wind speed.
- **Measured on 1 December 2026** (our wind model, 1 turbine, read-only test):
  - Dhule (2001–2021, 5.17 m/s): averaged year **2,077,677 kWh/yr** vs average of the
    real years **2,606,203 kWh/yr** → averaged year is **−20.3%**
    (real years range 1.94–3.12 GWh).
  - Karnataka (2001–2025, 6.40 m/s): −1.2%.
  - The effect is largest at moderate-wind sites, where wind spends much time near
    the steep part of the power curve.
- **Why it still matches HOMER:** HOMER was given the same averaged year, so both
  models agree — but both understate the real wind energy at sites like Dhule.
- **Also:** grid purchases and battery use look smoother/optimistic because calm
  spells and storms disappear. The solar effect has not been measured yet (expected
  smaller).
- **Options to build:** simulate a chosen real year; run all real years and average
  the results; or pick a typical year (TMY-style) instead of averaging hours.
- **Affects:** Generation, NPC — potentially the largest single accuracy issue for
  wind projects.

---

## 6. Grid and economics

### 6.1 Time-of-use (TOU) grid tariffs
- Grid uses one flat buy price and one sell price. Real tariffs vary by hour.
- **Where:** `core/simulation/grid_model.py`.
- **Affects:** NPC.

### 6.2 Renewable fraction uses a different formula from HOMER
- Ours: renewable energy delivered to load ÷ load. HOMER: 1 − grid purchases ÷
  (load + grid sales). Report figure only.
- **Affects:** Display.

### 6.3 LCOE test contradicts HOMER
- `tests/test_homer_alignment.py::test_lcoe_denominator_excludes_grid_sales` asserts
  the opposite of HOMER's definition (the code is right, the test is wrong). Rewrite it.

### 6.4 One-off costs in chosen years (all components) — build when a project needs it
- Today O&M is the same every year, so a big repair (gearbox overhaul in year 10,
  converter refurbishment, PV inverter replacement, battery augmentation) can only be
  spread evenly, which mis-discounts it slightly.
- **To build:** per-component table "year → cost", each cost discounted in its own
  year and added to NPC. Replaces the removed wind maintenance flag. Priority:
  medium-low (decision of 1 December 2026). A turbine downtime calendar is **not**
  planned — use Availability loss %.
- **Where:** `core/economics/evaluator.py`, component configs, Components page.

### 6.5 Net metering (grid setting exists, not modelled)
- With net metering, exported energy offsets purchases at the retail price within
  the billing period (monthly or annual). Today sales are always paid at the
  sellback price. Large NPC effect where it applies (rooftop / C&I in India).
- **Where:** `core/economics/evaluator.py` (grid energy cost), `core/components/grid.py`.
- Build when a project needs it; the tick box stays visible until then (decision of
  1 December 2026).

### 6.6 CO₂ emissions output (grid setting exists, not reported)
- Emissions = grid purchases (kWh) × g/kWh, optionally minus credit for exports.
  Show on the Results page; HOMER reports it. About 1–2 hours.
- **Where:** `core/simulation/results.py` or Results page; value already in
  `core/components/grid.py:113`.

### 6.7 Other grid features not modelled
- Demand charges, fixed monthly charges / interconnection cost, grid outages.

---

## 7. Not built yet (larger features)

- Multi-year simulation.
- Advanced (kinetic) battery model.
- 15-minute runs validated against HOMER.
- **Run history:** results in `projects/*/outputs/` are overwritten on every run with
  no record of inputs or code version. Needed before the AI / PostgreSQL roadmap.
- AI assistant (HyREO AI roadmap): PostgreSQL for run history and summaries; hourly
  data stays in files; the LLM explains, Python/SQL does the numbers.

---

## 8. Deployment and maintenance

### 8.1 Pin all library versions
- `requirements.txt` pins pandas, plotly, requests and streamlit, but **numpy, scipy,
  openpyxl and pytest are unpinned**. The server may install newer versions than the
  development PC and results could shift. Pin them to the versions in the local venv.

### 8.2 Server deployment
- Deploy with `git clone` into a new folder on the Windows server, venv +
  `pip install -r requirements.txt`, recreate
  `.venv\Lib\site-packages\insolare_project_root.pth` with the server path, test on a
  spare port, then switch over. Updates: `git pull` → reinstall if requirements changed
  → restart.
- Set the app to start **at boot** (Task Scheduler "At startup" or a Windows service),
  not at user log-on.
- Optional later: a one-click `update_server.ps1`; GitHub Actions to run tests on push.

### 8.3 Docker — not now
- Revisit only if moving to a Linux server or the cloud, running several servers, or
  adding PostgreSQL with one-command start-up. On Windows Server it adds more
  complexity than it removes for this pure-Python app.
