# Hybrid Renewable Energy Engine
## Calculation Methodology and Verification Reference

Document date: 22 October 2026 | Revision: 1.1 (1 December 2026: the optional PV clearness cap was removed from the engine — formula PV-01 is retired; see `docs/CHANGELOG.md`. No other calculation changed.)

Purpose: Explain how the inspected engine converts project inputs into generation, dispatch, storage, reliability, economics and optimal sizing results. This document describes the implementation present in this workspace; it is not a certification of equivalence to every HOMER Pro model.

## Contents

1. Scope and calculation flow
2. Symbols, units and input ownership
3. Time series and load calculations
4. Solar PV calculation chain
5. Wind calculation chain
6. Converter calculations
7. Battery energy and power calculations
8. Battery temperature and degradation
9. Dispatch and grid calculations
10. Energy accounting and annual results
11. Operating reserve and feasibility
12. Lifecycle economics
13. Optimization calculations
14. Worked numerical examples
15. Verification procedure and limitations
16. Equation-to-code and test register

## 1. Scope and calculation flow

The operating architecture has PV and battery on a DC bus, and wind, load and grid on an AC bus. A bidirectional converter connects the buses. The implemented controller is renewable_first. No diesel generator or fuel consumption calculation is in the active simulation chain.

Calculation sequence:

Project configuration + selected design + load/resources → representative-year preparation → resampling and load scaling → timestep PV/wind generation → battery temperature availability → renewable-first dispatch → battery aging → timestep records → energy totals and renewable fraction → reserve/feasibility → lifecycle economics → candidate ranking.

The single-run entry point is core/simulation/run_project_simulation.py::run_project_simulation. The timestep engine is core/simulation/simulator.py::HybridSystemSimulator.run. Optimization repeats that simulation for alternative DesignPoint values.

The calculation scope includes the core engine and its load/resource preparation. Historical experiments, manual comparison scripts and dashboard plotting are supporting material rather than additional production physics. The separate wind_model_v2 is documented below but is not imported by the active simulator.

## 2. Symbols, units and input ownership

| Symbol | Meaning | Unit or convention |
|---|---|---|
| t; Δt | Timestep index; interval duration | index; hours |
| L; S; U | Requested, served and unmet load | kW AC |
| Ppv; Pw | PV and wind generation | kW DC; kW AC |
| Pc; Pd | Battery terminal charge and discharge power | kW DC |
| E; C; C0 | Stored energy; effective and nominal bank capacity | kWh |
| nB; nW | Battery strings; wind turbines | integer quantities |
| ηc; ηd; ηi; ηr | Charge, discharge, inverter, rectifier efficiencies | fractions |
| SOC; SOH | State of charge; state of health | percent |
| G; GT; G0h | Global horizontal, array-plane and extraterrestrial horizontal irradiance | W/m² |
| φ; λ; β; γ | Latitude, longitude, panel tilt, surface azimuth | degrees as inputs |
| δ; ω; θz; θ | Declination, hour angle, zenith, incidence | angles |
| N; r | Economic project life; real annual discount rate | years; fraction |

Trigonometric arguments are converted to radians in code. Surface azimuth is degrees west of south: 0° south, positive west, negative east. Δt = simulation_time_step_minutes / 60. A 15-minute interval has Δt = 0.25 h.

| Input source | Values used |
|---|---|
| projects/<name>/project.json | Site coordinates/timezone, timestep, project economics, shortage tolerance, load scaling |
| projects/<name>/components.json | Component capacities, efficiencies, currents, curves, costs, lifetimes and options |
| projects/<name>/inputs/load.csv | Interval-start timestamps and load_kw |
| projects/<name>/inputs/resources.csv | timestamp, ghi, ws50m, temperature; optional POA and clearness fields |
| DesignPoint | Selected PV kW, turbine count, battery string count, converter kW |

A single run without an explicit design selects the maximum option for each component. This is a fallback design, not an optimized result. Component enable flags still govern operation. A verifier should retain both the configuration and the actual DesignPoint.

All irradiance values passed through pv_model are treated as W/m² and divided by 1000, including aliases named *_kw_m2. Such names do not trigger a unit conversion appropriate to kW/m²; inputs must be checked accordingly. Costs must use one consistent currency; the engine does not convert currency.

## 3. Time series and load calculations

### 3.1 Interval averages and resampling

Source: core/timeseries.py::resample_interval_averages.

[TS-01] x_target,j = Σ_i(x_source,i × overlap_duration_ij) / target_interval_duration.

The implementation constructs the cumulative integral of each numeric column at source interval edges, interpolates that integral at target edges and differences it. Therefore Σ x_target Δt_target = Σ x_source Δt_source, apart from roundoff. An hourly interval becomes four identical 15-minute averages. Coarser intervals receive time-weighted means. The final source sample covers one complete source interval.

Timestamps must be unique and uniformly spaced, numeric values finite, and the total duration divisible into complete target intervals. Wind-speed integral conservation does not imply wind-energy conservation because the turbine curve is nonlinear. Likewise, changing the solar-geometry timestep can change PV production despite conserving the irradiance integral.

### 3.2 Multi-year resources

Source: run_project_simulation.py::_to_simulation_year.

[TS-02] x̄_m,h = mean of all available observations with month m and hour h.

The engine repeats each month's 24 hourly means for every day of that month in reference year 2001, creating 8,760 hourly rows. February 29 observations contribute to February's means, but the reference year has 28 February days. Single-year inputs bypass this collapse. The retained averaged columns are ghi, ws50m, temperature and, if present, g0_w_m2 and clearness_index. Optional measured POA is not retained by this multi-year collapse.

This removes daily weather variation and interannual chronology; averaging the weather is not equivalent to averaging independently simulated annual outputs.

### 3.3 Load generation, variability and scaling

Source: core/load.py::create_weekday_weekend_monthly_profile_load, scale_load_to_annual_energy, summarize_load.

[LD-01] Lbase,t = monthly weekday/weekend profile at hour(t).

[LD-02] Lraw,t = max(0, Lbase,t × Md × Mt), with Md = max(0, Normal(1, σday)) and Mt = max(0, Normal(1, σstep)).

Variability percentages are divided by 100 to obtain standard deviations. One daily multiplier is shared by all intervals of that date; a fresh timestep multiplier is sampled each interval. A saved random seed makes generation reproducible. Monthly multipliers, when used, multiply the supplied hourly profiles before generation.

[LD-03] Eload = Σ_t Lt Δt; a = Etarget / Eload; Lscaled,t = a Lt.

Annual-energy preservation rescales the variable profile to the unperturbed profile's total energy. User-requested annual scaling uses the same formula and rejects a zero-energy source or nonpositive target.

[LD-04] Lpeak = max(Lt); Lmean = mean(Lt); Lmin = min(Lt).

Constant load repeats the specified kW at every interval. Daily-profile load repeats each hourly entry across all subintervals of that hour. In all cases energy is power multiplied by interval hours, not simply the sum of kW samples.

### 3.4 Alignment

Load and resource row counts, timestep spacing and month/day/time sequences must match. Different calendar years can be accepted if their month/day/time structure agrees. The simulator additionally checks regularity against the selected Δt. This does not remove leap-day mismatches automatically.

## 4. Solar PV calculation chain

Source: core/simulation/pv_model.py. Output Ppv is DC power before inverter loss and clipping.

### 4.1 Irradiance selection and orientation

A nonmissing poa, poa_irradiance or poa_kw_m2 value is used directly in that priority order; it bypasses GHI decomposition and transposition. Otherwise GHI aliases are read and used as Geffective.

[PV-01] Retired 1 December 2026. This was the optional legacy clearness cap, Geffective = min(kT_cached, kT_max) × G0_cached (default kT_max = 0.82). It was not HOMER behaviour, was off in every project, and was removed once PV matched HOMER without it. The kT > 1 reset below is the only clearness adjustment. Missing site coordinates or timestamp bypass transposition and use the available irradiance directly. Default tilt is |latitude|; default azimuth is 0° south, including in the southern hemisphere. Configured tracking does not introduce a tracking calculation in this fixed-angle chain.

### 4.2 Solar position

Let D be the calendar day of year and n = D − 1. The production PV geometry deliberately uses zero-based n for its HOMER alignment convention.

[PV-02] δ = 23.45° sin[360°(284 + n)/365].

[PV-03] B = 360°(n − 1)/365.

[PV-04] EoT = 3.82[0.000075 + 0.001868 cos B − 0.032077 sin B − 0.014615 cos(2B) − 0.04089 sin(2B)] hours.

[PV-05] tc = timestamp.hour + minute/60 + second/3600 + Δt/2; ts = tc + λ/15 − Z + EoT; ω = 15°(ts − 12).

Z is the timezone offset in hours east of UTC. The timestamp labels the interval start; adding Δt/2 evaluates the sun at interval center. The project loader obtains Z using the timezone's current offset, rather than a historical per-timestamp daylight-saving series.

[PV-06] cos θz = sin φ sin δ + cos φ cos δ cos ω.

[PV-07] cos θ = sin δ sin φ cos β − sin δ cos φ sin β cos γ + cos δ cos φ cos β cos ω + cos δ sin φ sin β cos γ cos ω + cos δ sin β sin γ sin ω.

For nonflat panels, nonpositive GHI or center-point cos θz ≤ 0 returns zero. A flat panel returns GHI directly before the horizon and kT checks.

### 4.3 Extraterrestrial horizontal irradiance

[PV-08] Gon = 1367[1 + 0.033 cos(360°n/365)] W/m².

Define the interval edges ω1 = ω − πΔt/24 and ω2 = ω + πΔt/24 in radians. Clip them to the sunrise/sunset window ±ωs, where ωs = acos(−tan φ tan δ), with explicit polar-day/night handling.

[PV-09] G0h = max(0, (12 Gon / (πΔt)) [cos φ cos δ(sin ω2 − sin ω1) + (ω2 − ω1) sin φ sin δ]).

Derivation: extraterrestrial horizontal power is Gon cos θz; integration uses dω/dt = π/12 radians/hour. Divide the integrated energy by the full interval duration to obtain average W/m². The divisor remains the full Δt even for partial daylight.

### 4.4 Clearness and Erbs decomposition

[PV-10] kT = G / G0h, or 0 if G0h is effectively zero.

If kT > 1, the code sets kT = 0.75 and replaces G with 0.75 G0h for downstream terms. This is an empirical HOMER-export alignment rule recorded in the repository, not asserted here as a universal physical law.

[PV-11] fd = 1 − 0.09 kT, for kT ≤ 0.22.

[PV-12] fd = 0.9511 − 0.1604 kT + 4.388 kT² − 16.638 kT³ + 12.336 kT⁴, for 0.22 < kT ≤ 0.80.

[PV-13] fd = 0.165, for kT > 0.80.

[PV-14] Gd = fd G; Gb = max(0, G − Gd).

Gd and Gb are diffuse and beam components on the horizontal plane. They are not direct normal irradiance.

### 4.5 HDKR transposition

[PV-15] Rb = max(0, cos θ) / max(cos θz, 0.01745).

[PV-16] Ai = min(1, Gb / [Gon max(cos θz, 0.01745)]); f = sqrt(Gb/G).

[PV-17] GT,beam = Gb Rb.

[PV-18] GT,diffuse = Gd{(1 − Ai)(1 + cos β)/2 × [1 + f sin³(β/2)] + Ai Rb}.

[PV-19] GT,ground = G ρ (1 − cos β)/2; GT = max(0, GT,beam + GT,diffuse + GT,ground).

ρ = ground_reflectance_pct/100. The zenith denominator floor prevents large near-horizon tilt factors. Ai uses instantaneous Gon cos θz with that floor; kT uses interval-averaged G0h. These denominators are intentionally different.

### 4.6 Cell temperature and PV power

Let Ta be ambient °C, NOCT the configured nominal operating cell temperature, ηSTC = efficiency_stc_pct/100, α = temperature_coefficient_pct_per_degC/100, and τα = 0.9.

[PV-20] A = (NOCT − 20) GT/800; q = ηSTC/0.9.

The heat balance is Tc = Ta + A[1 − ηSTC(1 + α(Tc − 25))/0.9]. Moving terms in Tc to the left gives:

[PV-21] Tc = [Ta + A(1 − q + 25qα)] / (1 + Aqα).

The denominator must be finite and positive. With temperature effects disabled, Tc is reported as ambient and the power temperature factor is 1.

[PV-22] FT = max(0, 1 + α(Tc − 25)); Ppv = max(0, Ypv fpv [GT/1000] FT).

Ypv is selected rated DC kW and fpv is the derating fraction clamped to [0,1]. The reference irradiance is 1 kW/m². There is no clipping at rated PV kW in this equation; inverter limits are applied during dispatch. Module efficiency influences cell temperature but is not multiplied again into rated-capacity power.

### 4.7 Cached clearness-index calculation is a separate path

Source: core/resources.py::_compute_g0_for_timestamp, add_clearness_index.

The resource helper uses calendar D directly: δ = 23.45° sin[360°(D − 81)/365], Gon = 1367[1 + 0.033 cos(360°(D − 1)/365)], and its EoT angle uses (D − 1). It integrates between actual timestep start/end with daylight clipping and the same 12/(πΔt) factor. Cached kT = G/G0 only when G0 > 10 W/m²; otherwise 0.

These day-index conventions are not identical to the active PV geometry. Since the legacy cap was removed (1 December 2026), the cached fields are display-only and do not enter the PV calculation. A verifier should not assume that cached G0/kT exactly equals the PV model's internally recalculated values.

## 5. Wind calculation chain

Source: core/simulation/wind_model.py::compute_wind_power_output and simulator.py::_get_wind_kw.

[WN-01] vhub = max(0, v50) (hhub/50)^0.14.

The reference is ws50m in m/s. The active simulator passes a fixed 50 m reference and exponent 0.14; positive heights are required.

[WN-02] Pcurve(v) = P0 + (v − v0)(P1 − P0)/(v1 − v0).

This is linear interpolation between the surrounding power-curve points for one turbine. Below the first speed, the first power is returned; above the last, the last power is returned. Duplicate surrounding speed values return the lower point's power. The active model has no separate cut-in/cut-out override; these must be represented properly by the supplied curve.

[WN-03] ρair = 1.225 × 288.15/(Ta + 273.15), if wind temperature effects are enabled; otherwise ρair = 1.225 kg/m³.

[WN-04] Fρ = ρair/1.225; Pgross = nW Pcurve(vhub) Fρ.

[WN-05] Floss = Π_j[1 − clamp(lossj, 0, 100)/100]; Pwind = max(0, Pgross Floss); total_loss_pct = 100(1 − Floss).

The seven loss categories are availability, turbine performance, environmental, other, wake, electrical and curtailment. Losses multiply rather than add. Temperature correction assumes fixed pressure; elevation and pressure are not used. Density scales power and can therefore raise curve power above the curve's stated rating; there is no separate nameplate cap here.

### 5.1 Separate wind model v2 — inactive in the simulator

Source: core/simulation/wind_model_v2/wind_model_v2.py::compute_wind_power_output_v2.

[WN-V2-01] vhub = v50(hhub/50)^0.143; vcorr = vhub(ρair/1.225)^(1/3).

[WN-V2-02] P = nW Pcurve(vcorr) Floss if cut_in ≤ vcorr < cut_out; otherwise P = 0.

Defaults are cut-in 3 m/s and cut-out 25 m/s. Density is applied to speed before curve lookup, rather than as an output multiplier. This file exists in the inspected working tree but is not the wind model called by HybridSystemSimulator. The two paths must not be combined when reproducing a production result.

## 6. Converter calculations

Source: core/simulation/converter_model.py.

[CV-01] Ci = selected converter kW; Cr = Ci × rectifier_relative_capacity_pct/100.

Ci is inverter AC output capacity. Cr is rectifier AC input capacity. Efficiencies are constant, clamped to [0,1]; attributes expressed as percentages are divided by 100.

[CV-02] Pdc,used = min(Pdc,request, Ci/ηi); Pac,out = ηi Pdc,used.

[CV-03] Ploss,i = Pdc,used − Pac,out; Pclip,dc = Pdc,request − Pdc,used.

[CV-04] Pac,used = min(Pac,request, Cr); Pdc,out = ηr Pac,used; Ploss,r = Pac,used − Pdc,out; Pclip,ac = Pac,request − Pac,used.

Zero efficiency/capacity prevents conversion. A disabled converter returns zero flows. The dispatch layer tracks unused PV as excess, with energy-balance checks catching inconsistent disabled-component paths. Inverter AC capacity is shared by PV-to-load, battery-to-load and PV export within each timestep. Rectifier input capacity and battery terminal charge allowance are also shared. No part-load efficiency, standby draw, reactive power or thermal dynamics are modeled.

## 7. Battery energy and power calculations

Source: core/simulation/battery_soc.py::update_battery_state and simulation/dispatch.py.

[BT-01] C0 = nB × nominal_capacity_kwh_per_string; Einitial = C0 × initial_SOC/100.

[BT-02] ηc = ηd = sqrt(max(roundtrip_efficiency_pct/100, 0.0001)).

The helper floors the roundtrip fraction at 0.0001, giving a minimum one-way efficiency of 0.01. It does not itself cap efficiencies above 100%; valid configuration is required. Battery roundtrip efficiency excludes inverter and rectifier losses.

[BT-03] E = C × SOC/100; Emin = C × minimum_SOC/100; Hc = max(0, C − E); Hd = max(0, E − Emin).

[BT-04] Pc,hardware = Vnom Icharge,string nB/1000; Pd,hardware = Vnom Idischarge,string nB/1000.

Strings are modeled in parallel: current scales with string count, voltage does not. Degradation changes energy capacity but does not reduce these hardware power limits.

[BT-05] Pc = min(Psurplus, Pc,hardware, Hc/(ηc Δt)); ΔEc = ηc Pc Δt.

[BT-06] Pd = min(Pdeficit,dc, Pd,hardware, Hd ηd/Δt); ΔEd = Pd Δt/ηd.

[BT-07] Enew = clamp(E + ΔEc − ΔEd, 0, C); SOCnew = 100 Enew/C.

The battery-step helper gives charging priority if surplus is positive; otherwise it discharges on deficit. Each helper call chooses one action. Full dispatch can invoke several helper calls sequentially, so that local rule should not be interpreted as an unconditional timestep-wide prohibition on both reported flows. The minimum SOC limits discharge; it never creates energy to lift an initially low SOC to the floor.

[BT-08] Qthroughput,t = Pd Δt/ηd; Qcumulative,new = Qcumulative,old + Qthroughput,t.

This throughput is internal storage withdrawal, including discharge loss. Charging does not increment it. Converter loss is excluded. It is not two-way terminal energy and not simply AC delivered. The same basis is used in annual throughput and economic battery life.

Battery terminal discharge Pd is reported as battery_discharge_dc_kw; AC delivery ηi Pd is battery_discharge_kw. Battery charge is terminal DC power. The active update contains no explicit self-discharge subtraction.

## 8. Battery temperature and degradation

### 8.1 Reversible temperature availability

Source: battery_soc.py::compute_temperature_correction_factor and simulator.py::run.

[AG-01] FT,bat = clamp(d0 + d1 Ta + d2 Ta², 0.01, 1).

[AG-02] Eprotected = min(E, C(1 − FT,bat)); Edispatch = E − Eprotected; Cdispatch = C − Eprotected.

Dispatch runs on this accessible state, then Eprotected is added back to stored energy. Warming can make it accessible again; it is not destroyed. This bottom-reserve approximation is distinct from simply multiplying all stored energy by temperature factor. Ambient temperature stands in for battery temperature; no thermal state equation is solved.

### 8.2 EFC aging

Let RDL be replacement_degradation_limit_pct, Qlife,string the lifetime throughput allowance per string, and Cstring the nominal per-string capacity.

[AG-03] EFC_EOL = Qlife,string/Cstring; kfade = RDL/EFC_EOL; EFC = Qcumulative/C0; Fcycle = kfade × EFC.

Fcycle and RDL are percentage points of capacity loss. String count cancels when deriving kfade. Missing/zero positive allowances disable this calibrated EFC fade path.

### 8.3 Alternative depth-of-discharge aging

Source: battery_soc.py::accumulate_cycle_damage.

[AG-04] DoD = |SOCreversal − SOCstart|/100; Ncycles(DoD) = A DoD^(−βcycle).

[AG-05] ΔDdamage = 0.5/Ncycles = 0.5 DoD^βcycle/A; Ddamage = Σ ΔDdamage; FDoD = RDL × Ddamage.

Enabled when cycle_life_a and cycle_life_beta are both positive; it replaces EFC cycle fade. A direction reversal closes one half-cycle. Idle steps do not close cycles. The final open half-cycle is not explicitly closed at the end of the run. This is a reversal-based approximation, not a full rainflow cycle-counting algorithm.

### 8.4 Calendar aging and temperature acceleration

[AG-06] Fcalendar = calendar_rate_pct_per_year × elapsed_hours/8760.

If activation energy is positive, calendar rate positive and temperature exists, use:

[AG-07] rate(T) = rate_ref exp[(Ea/kB)(1/Tref,K − 1/TK)], where kB = 8.617333×10^−5 eV/K and TK = Ta + 273.15.

[AG-08] Fcalendar = Σ_t rate(Tt) Δt/8760.

At reference temperature the exponent is zero and rate equals rate_ref. Nonpositive Kelvin inputs fall back to the base rate. This normalized Arrhenius model does not implement the full HOMER Advanced Storage Model.

### 8.5 Combining fade and preserving energy

[AG-09] Fdominant = max(Fcycle, Fcalendar, FDoD); SOH = max(100 − RDL, min(100, 100 − Fdominant)); Cnew = C0 SOH/100.

[AG-10] Enew = min(Ebefore_fade, Cnew); adjustment = Ebefore_fade − Enew; SOCnew = 100 Enew/Cnew.

The dominant-fade maximum is a deliberate implementation choice; fade mechanisms are not added. Fade is applied after each dispatch step. Energy clipped by a smaller capacity is recorded in battery_degradation_energy_adjustment_kwh. At the SOH floor the simulator does not physically replace the battery or reset throughput; replacement expenditure is projected separately in economics.

## 9. Dispatch and grid calculations

Source: core/simulation/dispatch.py::run_dispatch_step. Each allocation deducts power from the remaining source, remaining load, converter capacity and charge allowance before the next allocation.

### 9.1 Exact operating order

1. Wind directly supplies load: Wload = min(Pw, L).
2. PV supplies remaining load through the inverter: PVload,AC = min(Lremaining, Ci,remaining, ηi Ppv,remaining). DC consumption is PVload,AC/ηi.
3. Remaining PV charges the battery directly on DC, subject to BT-05. A single shared charge-power allowance is established before charging begins.
4. Remaining wind charges the battery through the rectifier: AC request = min(Wremaining, remaining_charge_allowance/ηr, Cr,remaining), additionally limited by the battery's updated space. DC output is ηr times that request.
5. Battery supplies remaining load through the unused inverter: DC request = min(Pd,max, Lremaining/ηi, Ci,remaining/ηi). The committed withdrawal uses BT-06.
6. Remaining PV passes through unused inverter capacity for potential export. Wind surplus and that AC PV surplus form export availability. DC PV that cannot pass through the inverter is excess.
7. Grid import supplies the remaining deficit; any final remainder is unmet load.

No price-aware grid charging, forecasting, fuel scheduling or optimization of hourly dispatch is performed. The optimizer chooses sizes while retaining this dispatch rule.

### 9.2 Grid and curtailment

Source: core/simulation/grid_model.py.

[GD-01] Pexport = min(Psurplus,AC, sale_capacity), when export is allowed; otherwise 0.

[GD-02] Pexcess = Psurplus,AC − Pexport + Ppv,curtailed,DC.

[GD-03] Pimport = min(Lremaining, purchase_capacity), when import is allowed; otherwise 0; U = max(0, Lremaining − Pimport); S = L − U.

An unspecified capacity is represented numerically by 10^12 kW. Default import/export permissions follow grid.enabled. The grid helpers use allow_import/allow_export for allocation; custom objects with contradictory enabled and permission flags need careful review.

excess_energy_kw combines AC surplus and DC clipping at their accounting boundaries; it is not a single physically delivered AC stream. PV may be converted before export acceptance is checked, so the model can report conversion loss even on subsequently rejected AC surplus.

## 10. Energy accounting and annual results

Source: simulation/energy_balance.py and simulator.py::_build_summary.

[EN-01] Ppv + Pw + Pimport + Pd,DC = S + Pc,DC + Pexport + Pexcess + Ploss,i + Ploss,r.

This is a system electrical-boundary balance. Battery internal efficiency losses are outside this equation because charge/discharge are measured at terminals. Battery internal energy continuity is separately given by BT-07 and AG-10.

[EN-02] mismatch = left_side − right_side; pass if |mismatch| ≤ 10^−6 kW, with every checked flow finite and nonnegative.

An annual total alone can hide opposite-sign timestep errors; the validator checks every row. NaN, infinity and negative flows fail even if arithmetic cancellation occurs.

[EN-03] Efield = Σ_t Pfield,t Δt.

This applies to load, served/unmet load, PV, wind, grid import/export, battery terminal charge, DC discharge, AC discharge, excess, inverter/rectifier input/output and converter losses. Annual internal battery throughput sums the already-energy-valued battery_internal_discharge_kwh field without multiplying by Δt again.

[EN-04] unmet_load_fraction_pct = 100 Eunmet/Eload for positive load; otherwise 0.

Final/minimum/maximum SOC are taken from post-fade timestep records. Final SOH and minimum effective capacity are similarly taken from records; the unrecorded initial state is not included in these extrema.

### 10.1 Renewable attribution

Let Rstored start at 0, even if the battery initially contains energy of unknown origin. Renewable charging adds the net internally stored energy after charge loss.

[EN-05] Rstored ← Rstored + renewable_charge_stored_kwh; sR = min(1, Rstored/ΔEd), when ΔEd > 0.

[EN-06] ER,battery,t = Pbattery,AC Δt sR; Rstored ← max(0, Rstored − ΔEd sR).

[EN-07] ER,direct = Σ(Wload + PVload,AC)Δt; ER,served = ER,direct + Σ ER,battery,t.

[EN-08] effective renewable fraction = min(1, ER,served/Eserved); gross renewable fraction = min(1, (Epv + Ewind)/Eserved).

Both fractions are 0 when served load is zero. Stored renewable attribution is consumed against withdrawal before unknown-origin initial energy; this is the implemented bucket rule rather than proportional perfect mixing. The renewable bucket is not explicitly reduced by degradation clipping, which should be considered when reviewing faded-battery renewable fractions. PV gross energy is DC and wind gross energy AC, so the gross fraction is a preconversion reporting indicator. The effective fraction is the one used by constraints.

## 11. Operating reserve and feasibility

Source: core/optimization/constraints.py.

[RS-01] Rrequired,t = aL Lt + apeak Lpeak + aPV Ppv,t + aW Pw,t.

Default fractions are aL = 0.10, apeak = 0, aPV = 0.80 and aW = 0.50. PV enters on its recorded DC basis; the other quantities are AC. These are implemented reserve coefficients, not a separately derived uncertainty model.

[RS-02] Rgrid = max(0, purchase_capacity − Pimport), or 10^12 kW for an enabled grid without a purchase limit; disabled grid gives 0.

Battery reserve is estimated from end-of-step post-fade energy and excludes recorded temperature-protected energy. Probe the accessible battery with an effectively unlimited DC deficit using the normal SOC/current/Δt limits.

[RS-03] Hhardware = max(0, Pd,hardware − Pd,DC,actual); Hinverter = max(0, Ci − max(Pinverter,AC,total, Pbattery,AC)); Rbattery = min(Hinverter, ηi min(Pprobe,DC, Hhardware)).

[RS-04] Ravailable = Rgrid + Rbattery; Rshort,t = max(0, Rrequired,t − Ravailable,t).

[RS-05] Ereserve_short = Σ Rshort,t Δt; Ecapacity_short = Eunmet + Ereserve_short; shortage_pct = 100 Ecapacity_short/Eload.

Zero load produces 0 shortage percent. A bare simulator summary initially equates shortage with unmet load; the project runner/optimization then applies reserve evaluation to obtain the complete shortage measure.

[RS-06] feasible = energy_balance_pass AND shortage_pct ≤ allowed_shortage_pct + 10^−9 AND 100 × effective_renewable_fraction + 10^−9 ≥ minimum_renewable_pct.

passes_operating_reserve is a diagnostic reporting whether every timestep has zero reserve shortfall. It is not a separate feasibility gate because reserve shortfall already contributes to shortage_pct. failure_reasons can include operating_reserve_failed while a candidate remains feasible under an allowed shortage tolerance.

The field reserve_shortfall_hours counts timesteps, not elapsed hours. For 15-minute data, multiply that count by 0.25 to obtain hours. Reserve evaluation is a post-dispatch diagnostic and does not reschedule battery energy to hold reserve. Grid reserve checks enabled and purchase capacity, but does not independently honor an allow_import=False override.

## 12. Lifecycle economics

Source: core/economics/evaluator.py::evaluate_candidate_economics.

### 12.1 Discount rate and time basis

Let inom,pct be nominal discount percentage and f,pct inflation percentage. For positive inflation:

[EC-01] ireal,pct = (inom,pct − f,pct)/(1 + f,pct/100); r = max(0, ireal,pct)/100.

With nonpositive inflation the loader uses nominal discount directly. Negative calculated real rates are floored at zero. Project life is floored at one year. Explicit EconomicAssumptions can supply a real rate directly. On project-loading failure the helper falls back to 20 years and 8% real; normal missing-field defaults in a loaded project are nominal 10% and inflation 6%.

[EC-02] CRF = r(1 + r)^N / [(1 + r)^N − 1]; AF = 1/CRF.

At zero rate, CRF = 1/N and AF = N. Derivation: AF is the present value of year-end payments Σ_y=1..N (1+r)^−y for integer N; CRF converts a present cost into a uniform annual cost. The implementation also accepts noninteger positive lives through the closed form.

### 12.2 Component and grid costs

For component j, size sj is PV kW, wind turbine count, battery string count or converter kW:

[EC-03] Capitalj = sj × capital_ratej; Replacementj = sj × replacement_ratej; OMj = sj × annual_fixed_OM_ratej.

[EC-04] Capital = Σ Capitalj; OMannual = Σ OMj; Gridannual = Eimport × tariffbuy − Eexport × tariffsell.

Rates are nonnegative and costs use one currency. Grid cost uses flat energy tariffs; no demand charges, time-of-use prices, taxes or net-metering bank are calculated here.

### 12.3 Battery replacement lifetime

[EC-05] Qlife,bank = nB Qlife,string; Lthroughput = Qlife,bank/Qannual,internal; LB = max(1, min(Lcalendar, Lthroughput)).

Zero/missing annual throughput or allowance falls back to calendar life. The string multiplier is essential because simulated throughput covers the full bank. PV/wind lifetimes are configured years, and converter lifetime uses inverter_lifetime_years. This economic battery life uses throughput/calendar limits; it does not derive replacement timing from simulated DoD damage or Arrhenius SOH.

### 12.4 Replacements and salvage

For component lifetime Lj:

[EC-06] mj = ceil(N/Lj) − 1; PVreplacement,j = Σ_k=1..mj Replacementj/(1+r)^(kLj).

Replacements occur strictly before project end; fractional replacement years are allowed. No replacement is charged exactly at N.

[EC-07] Lremaining,j = (mj + 1)Lj − N; PVsalvage,j = Replacementj × (Lremaining,j/Lj)/(1+r)^N.

Salvage is zero for nonpositive remaining life, lifetime or replacement cost. Straight-line remaining life is applied to replacement cost, not original capital cost.

### 12.5 NPC, annualized cost and LCOE

[EC-08] NPC = Capital + Σ PVreplacement,j − Σ PVsalvage,j + (OMannual + Gridannual) AF.

[EC-09] AnnualizedCapital = Capital CRF; AnnualizedTotal = NPC CRF.

[EC-10] LCOE = AnnualizedTotal/(Eserved + Eexport), if denominator > 10^−9; otherwise 0.

[EC-11] ComponentNPCj = Capitalj + PVreplacement,j + OMj AF − PVsalvage,j; GridNPC = Gridannual AF.

Total NPC reconciles to the four component NPC values plus GridNPC. Export revenue lowers cost and exported kWh also enter the LCOE denominator. A zero-denominator LCOE of 0 is a code fallback, not evidence of free energy.

The simulation-period energy totals are treated as annual by the economic evaluator without duration normalization. A representative complete year is therefore required for intended annual economics. It repeats that annual performance over project life; it does not simulate every future year's dispatch with physical replacement and progressive aging.

## 13. Optimization calculations

### 13.1 Discrete search-space sweep

Source: core/optimization/candidate_generator.py and optimizer.py.

[OP-01] Nraw = count(PV options) × count(wind options) × count(battery options) × count(converter options).

Options are deduplicated, clamped nonnegative and sorted. Disabled components contribute only 0. Reject candidates having positive PV or battery quantity with zero converter capacity. Every remaining design undergoes the same generation → dispatch → constraints → economics chain.

Ranking prioritizes successful runs, then feasible designs, then lower NPC, lower LCOE and shortage-related tie breakers as defined by OptimizationSweepResult.to_dataframe. The best feasible design is distinguished from the lowest-LCOE feasible design. A best row among infeasible candidates is not a feasible solution. Exhaustive evaluation establishes the best result only within the enumerated discrete space.

### 13.2 InSolare continuous/integer search

Source: core/optimization/insolare_optimizer.py.

[OP-02] x = (PV kW, integer wind count, integer battery count, converter kW); minimize NPC(x), subject to RS-06 and search bounds.

The implementation uses SciPy differential evolution, best1bin strategy, integer flags on counts and rounding on count decoding. Default settings: popsize 15, maxiter 50, tol 0.001, mutation range 0.5–1.0, recombination 0.7, seed 42, deferred updating and no final polish. Differential evolution is a numerical heuristic; a successful termination is not proof of a global optimum.

[OP-03] Scorefeasible = NPC; Scoreinfeasible = Ffloor + 10^12 max(0, shortage_pct − allowed_pct) + 10^11 max(0, minimum_renewable_pct − actual_renewable_pct).

[OP-04] Ffloor = max(10^18, 10^6[maximum_bound_capital + Eload N max(1, grid_buy_tariff)]).

Exceptions receive an additional large penalty. The floor is designed to make feasibility dominate economics; it is a scale heuristic rather than a formal upper bound on all possible feasible NPC values.

### 13.3 Automatic bounds

Explicit component Set Limits take precedence under the code's optimizer-mode condition. Otherwise the following heuristics are used:

[OP-05] PVmax = max(5000, round_to_100[2 Eload/(0.16 × 8760)]).

[OP-06] usable_string = Cstring(1 − minimum_SOC/100); Bmax = max(20, int[2.5(Eload/365)/usable_string] + 5).

[OP-07] Wmax = max(2 × maximum configured wind quantity, 4), when enabled with options; otherwise 4 when enabled or 0 when disabled.

[OP-08] Convertermax = max(3000, round_to_100[max(1.5 Lpeak, 0.5 PVmax)]).

Automatic lower bounds are zero. Disabled PV/battery/converter dimensions are fixed at zero. Wind explicit limits are checked before its enabled/options branch, so contradictory flags should be reviewed. A 100% minimum SOC makes the automatic battery-bound divisor zero and should be avoided or handled with explicit limits.

[OP-09] If a solution lies within 5% of an expandable upper bound, multiply that upper bound by 1.5 and rerun, up to two expansion rounds by default. Explicit user upper limits are not expanded.

The final design is evaluated again in the main process. Review its feasibility and algorithm convergence status independently. Auto bounds use 365 days and 8760 hours and are sizing heuristics, not additional generation physics.

## 14. Worked numerical examples

These examples are intentionally illustrative. They are not represented as saved results for any particular project. Values below use the equations above; the accompanying evidence appendix records independently checked arithmetic.

### 14.1 PV temperature and DC production

Inputs: Ypv = 1000 kW, fpv = 0.90, GT = 800 W/m², Ta = 30°C, NOCT = 45°C, ηSTC = 20%, α = −0.4%/°C = −0.004/°C.

A = (45 − 20)800/800 = 25°C. q = 0.20/0.9 = 0.222222. Tc = [30 + 25(1 − 0.222222 + 25 × 0.222222 × −0.004)]/[1 + 25 × 0.222222 × −0.004] = 50.000°C.

FT = 1 − 0.004(50 − 25) = 0.90. Ppv = 1000 × 0.90 × 0.8 × 0.90 = 648 kW DC. With an unconstrained 96% inverter the corresponding AC output is 622.08 kW and inverter loss is 25.92 kW.

### 14.2 Wind curve and losses

Given hub speed 6.5 m/s and curve points (6 m/s, 250 kW), (7 m/s, 450 kW), interpolation gives 250 + 0.5(450 − 250) = 350 kW per turbine. Two turbines at standard density give 700 kW. Two 10% losses give a net factor of 0.9 × 0.9 = 0.81: net wind = 567 kW, total loss = 19%.

### 14.3 Battery energy, current and throughput

Inputs: two 100 kWh strings, nominal voltage 500 V, charge/discharge current 100 A per string, roundtrip efficiency 81%, initial SOC 50%, minimum SOC 20%, Δt = 0.25 h.

C0 = 200 kWh; initial E = 100 kWh; Emin = 40 kWh; ηc = ηd = 0.9. Hardware limit = 500 × 100 × 2/1000 = 100 kW in each direction.

Charging from 80 kW surplus: space-based input limit = (200 − 100)/(0.9 × 0.25) = 444.444 kW. Actual Pc = min(80, 100, 444.444) = 80 kW. Stored increase = 80 × 0.25 × 0.9 = 18 kWh. New E = 118 kWh; SOC = 59%.

In a subsequent interval requesting 60 kW DC discharge: energy limit = (118 − 40)0.9/0.25 = 280.8 kW. Actual Pd = 60 kW. Internal withdrawal = 60 × 0.25/0.9 = 16.6667 kWh. New E = 101.3333 kWh; SOC = 50.6667%; throughput increases by 16.6667 kWh. At 96% inverter efficiency, AC output = 57.6 kW and inverter loss = 2.4 kW.

### 14.4 Full dispatch balance

One-hour interval: load 100 kW, wind 30 kW, PV 50 kW DC, inverter efficiency 0.96, inverter capacity 100 kW AC, battery has enough energy and power. Wind supplies 30; PV supplies 48 AC using 50 DC; remaining load is 22 AC. Battery supplies 22/0.96 = 22.916667 kW DC. Total inverter loss = 2 + 0.916667 = 2.916667 kW.

Supply = 50 + 30 + 22.916667 = 102.916667 kW. Accounted uses = served load 100 + inverter loss 2.916667 = 102.916667 kW. With ηd = 0.9, battery internal withdrawal is 25.462963 kWh; it is intentionally larger than its terminal output.

### 14.5 Reserve shortage versus unmet load

Given load 100, PV 50 DC and wind 30 AC, default required reserve = 0.10(100) + 0.80(50) + 0.50(30) = 65 kW. If grid headroom is 40 kW and additional battery reserve 15 kW, reserve shortfall = 10 kW.

For a 15-minute step, reserve-shortfall energy = 10 × 0.25 = 2.5 kWh. If unmet load is 5 kW during the same step, unmet energy = 1.25 kWh and capacity shortage = 3.75 kWh. Against that interval's 25 kWh requested load, the illustrative shortage fraction is 15%; annual evaluation uses whole-year sums. The shortfall counter increases by 1, representing 0.25 elapsed hours here.

### 14.6 Aging

Suppose per-string capacity = 100 kWh, per-string lifetime internal throughput = 100,000 kWh, RDL = 20%. EFC_EOL = 1000; kfade = 0.02 percentage points/EFC. A two-string bank with cumulative withdrawal 20,000 kWh has EFC = 100; cycle fade = 2 percentage points.

If calendar fade is 3 percentage points, dominant fade = max(2,3,0) = 3. SOH = 97%, capacity = 194 kWh. If stored energy before fade is 198 kWh, 4 kWh is clipped, recorded as an adjustment, and the resulting SOC is 100%. No replacement is performed in that timestep.

### 14.7 Lifecycle economics

Illustrative aggregate costs in one consistent currency: N = 20 years, r = 5%, capital = 1,000,000; annual O&M = 20,000; annual grid purchases = 100,000 kWh at 9; exports = 20,000 kWh at 2. A component replacement costs 200,000 with 12-year lifetime. Eserved = 300,000 kWh/year.

Annual grid net cost = 100,000 × 9 − 20,000 × 2 = 860,000. CRF = 0.080242587; AF = 12.462210343. One replacement occurs at year 12: present cost = 200,000/(1.05)^12 = 111,367.484. Remaining life at year 20 = 24 − 20 = 4 years; salvage present value = 200,000(4/12)/(1.05)^20 = 25,125.966.

NPC = 1,000,000 + 111,367.484 − 25,125.966 + (20,000 + 860,000)12.462210343 = 12,052,986.620. Annualized total = 967,162.830. LCOE = 967,162.830/(300,000 + 20,000) = 3.022384 per kWh. Rounding can affect the last displayed digit.

## 15. Verification procedure and limitations

### 15.1 Reproduce one reported design

1. Preserve project.json, components.json, input CSVs, code revision and any working-tree changes. Record the selected DesignPoint, run mode, timestep, constraints, assumptions and seed.
2. Confirm input units, duration and timestamp alignment. Inspect whether representative-year collapse or measured POA is active.
3. Recompute one daytime PV interval through geometry, Erbs, HDKR, temperature and power. Retain intermediate values; the standard timestep CSV does not include every PV intermediate.
4. Recompute one wind interval using the actual configured curve, fixed shear exponent, density flag and multiplicative losses.
5. Trace one surplus and one deficit interval through the seven dispatch steps. Verify shared converter capacity and shared battery charge current limits.
6. Reconcile battery stored-energy changes with internal charge/discharge efficiency, temperature-protected reserve and degradation adjustments. Do not use the terminal-bus equation as the only battery-state check.
7. Sum power × Δt for annual quantities; sum internal-discharge kWh directly. Compare with summary fields.
8. Recompute reserve shortfall, total capacity shortage and effective renewable fraction. Check feasibility separately from diagnostic reason strings.
9. Recompute component capital/O&M, economic battery lifetime, replacement years, salvage, NPC and LCOE. Use the actual tariffs and real discount rate.
10. For optimization, confirm all candidates use the same weather, load and assumptions. Check final feasibility, search bounds, convergence and whether reported rank is NPC or LCOE.

### 15.2 Existing validation evidence

docs/VALIDATION.md reports a Dhule comparison dated 9 October 2026 against HOMER Pro 3.18.4, including near agreement for that specific configuration. Its archived benchmark evidence is described as residing on validation-archive. These are repository-recorded historical claims, not newly reproduced results in this inspection.

The same validation note identifies a different HOMER renewable-fraction definition and remaining near-horizon PV differences. It also states that idealized-battery comparison requires no in-year fade. Agreement for that case must not be extrapolated to tracking, other climates, full battery ASM or every tariff regime.

### 15.3 Material review findings

| Item | Implemented behavior | Verification implication |
|---|---|---|
| Annual economics | Simulation totals reused as annual | Use a complete representative year or explicitly normalize externally |
| Battery aging | Dominant fade, EOL floor, no physical replacement | Review assumptions separately from replacement costs |
| Economic battery life | Throughput/calendar limit | Does not follow simulated DoD/Arrhenius EOL |
| Weather climatology | Repeated monthly mean days | Loses extremes, autocorrelation and interannual sequences |
| Solar cached geometry | Different day indexing from production PV | Display-only since the legacy cap was removed (1 December 2026) |
| Irradiance aliases | All treated as W/m² | Validate values despite *_kw_m2 names |
| Wind active/v2 | Only original model imported | Do not apply v2 equations to active results |
| Renewable bucket | Initial charge unknown; bucket-first attribution | Not HOMER's grid-purchase-based fraction |
| Shortfall duration | Count of intervals named hours | Multiply by Δt for elapsed hours |
| Default panel azimuth | South in both hemispheres | Check southern-hemisphere orientation explicitly |
| Grid/converter settings | Permission flags and enable states can conflict in custom inputs | Confirm physical and cost configuration agrees |
| Optimization | Exhaustive discrete space or bounded heuristic DE | Report bounds, feasibility and convergence with optimum claims |

Inspection did not alter engine calculations or existing project results. New execution evidence and document-generation details are in CALCULATION_EVIDENCE.md. This document is an implementation reference: no independent literature validation or fresh HOMER execution was performed.

## 16. Equation-to-code and test register

Function names are stable lookup anchors; the accompanying evidence appendix also captures file hashes and function line numbers for this inspected snapshot. Tests below are relevant existing checks, not claims that they passed during this documentation task.

| Equation group | Implementation file and principal function | Relevant existing tests |
|---|---|---|
| TS-01 | core/timeseries.py::resample_interval_averages | test_simulator_time_step.py; test_production_feasibility_guards.py |
| TS-02; alignment | core/simulation/run_project_simulation.py::_to_simulation_year; _validate_matching_timestamps | test_run_project_simulation.py; test_simulation_timestamps.py |
| LD-01–04 | core/load.py::create_weekday_weekend_monthly_profile_load; scale_load_to_annual_energy; summarize_load | test_load.py |
| PV-01–22 | core/simulation/pv_model.py::compute_pv_power_from_resource_row; compute_poa_from_ghi; compute_cell_temperature_c; compute_pv_power_output | test_pv_model.py; test_pv_homer_regression.py; test_pv_transposition_compare.py |
| Cached clearness | core/resources.py::_compute_g0_for_timestamp; add_clearness_index | test_resources.py |
| WN-01–05 | core/simulation/wind_model.py::compute_wind_power_output; simulator.py::_get_wind_kw | test_wind_component.py; test_homer_alignment.py |
| WN-V2 | core/simulation/wind_model_v2/wind_model_v2.py::compute_wind_power_output_v2 | Separate inactive implementation; no dedicated v2 test file identified |
| CV-01–04 | core/simulation/converter_model.py::convert_dc_to_ac; convert_ac_to_dc | test_converter_model.py; test_converter_component.py |
| BT-01–08 | core/simulation/battery_soc.py::update_battery_state; simulator.py::run | test_battery_energy_accounting.py; test_battery_throughput_accounting.py; test_battery_shared_charge_limit.py |
| AG-01–10 | core/simulation/battery_soc.py::apply_capacity_fade; accumulate_cycle_damage; compute_arrhenius_calendar_rate; simulator.py::run | test_battery_energy_accounting.py; test_regression_fixes.py |
| Dispatch; GD-01–03 | core/simulation/dispatch.py::run_dispatch_step; grid_model.py::compute_grid_import; compute_grid_export | test_grid_component.py; test_homer_alignment.py; test_production_feasibility_guards.py |
| EN-01–08 | core/simulation/energy_balance.py::validate_energy_balance; simulator.py::_build_summary | test_battery_energy_accounting.py; test_homer_alignment.py |
| RS-01–06 | core/optimization/constraints.py::evaluate_candidate_constraints; _evaluate_operating_reserve | test_constraints_optimizer.py; test_optimization_constraints_battery.py |
| EC-01–11 | core/economics/evaluator.py::evaluate_candidate_economics; _battery_lifetime_years | test_economics_optimizer.py; test_battery_throughput_accounting.py |
| OP-01 | core/optimization/candidate_generator.py::generate_design_candidates; optimizer.py::run_optimization_sweep | test_optimizer.py |
| OP-02–09 | core/optimization/insolare_optimizer.py::run_insolare_optimizer; _insolare_objective; _auto_derive_bounds | Inspect optimizer configuration and final feasibility; no dedicated DE test file identified |

### Reviewer sign-off record

Project / design reviewed: ____________________

Input and code snapshot: ____________________

Equations and units checked by / date: ____________________

Timestep and annual reconciliation checked by / date: ____________________

Economics and optimization checked by / date: ____________________

Open observations and disposition: ____________________
