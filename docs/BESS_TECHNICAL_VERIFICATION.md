# Battery Energy Storage System
Technical specification, calculation methodology and verification guide

Hybrid Renewable Energy Engine | Separate BESS reference | Revision 1.1

Prepared: 26 October 2026. Revised: 1 December 2026 — removed the unused battery `string_size` and converter `parallel_with_ac_generator` settings from the model (see `docs/CHANGELOG.md`); no change to any calculation.

Purpose: Give an engineering reviewer a complete explanation of the implemented battery model, its converter interfaces, operating decisions, energy accounting, degradation and economic treatment. PV, wind and grid are explained only to establish the battery's operating context.

Document basis: Source-code inspection of this workspace. Equations describe implemented behavior. Worked examples are identified as illustrative; configuration snapshots are identified by project. This document does not assert manufacturer certification or full HOMER Advanced Storage Model equivalence.

## Document control and reading guide

| Item | Description |
|---|---|
| Document owner | Hybrid renewable energy engine project |
| Intended reviewer | Battery, power-system, simulation or techno-economic verification engineer |
| Primary scope | BESS and its shared inverter/rectifier |
| Source of truth | Executable implementation and validated component configuration |
| Formula format | Numbered editable Word equations; variables and units defined beside each group |
| Main verification sequence | Specification → capacity and current limits → conversion → dispatch → energy state → aging → reserve → economics |
| Supporting evidence | Appendix A: project settings; Appendix B: source locations and hashes; Appendix C: arithmetic and document checks |

The battery is an energy reservoir on the DC bus. At each interval, the engine limits charge and discharge by current, available stored energy, SOC limits and converter availability. Temperature can restrict accessible energy; aging can reduce permanent capacity. Lifetime replacement costs are calculated separately from the battery's runtime state.

## Contents

1. Hybrid-system context
2. Battery specification and input dictionary
3. Symbols, units and accounting boundaries
4. Bank sizing, initialization and usable energy
5. Converter specification and calculation
6. Charging, discharging and state update
7. Dispatch sequence and shared limits
8. Temperature-dependent accessible energy
9. Throughput, cycling and capacity degradation
10. Renewable attribution, reserve and feasibility
11. Output fields and energy reconciliation
12. BESS and converter economics
13. Battery sizing in optimization
14. Worked verification examples
15. Implementation assumptions and review findings
16. Reviewer acceptance procedure and code register

## 1. Hybrid-system context

### 1.1 Electrical arrangement

PV produces DC power. Battery charging and discharge are measured on the DC bus. Wind produces AC power. The load and grid are connected to the AC bus. The inverter converts DC to AC; the rectifier converts AC to DC. Both functions belong to one configured system converter, with separate directional capacity allowances in the model.

| Power path | Interface | Relevance to BESS |
|---|---|---|
| PV → battery | Direct DC | Charge losses inside the battery apply; system inverter/rectifier losses do not apply on this path |
| Wind → battery | AC → rectifier → DC | Rectifier loss and battery charge loss both apply |
| Battery → load | Internal storage → DC terminal → inverter → AC | Battery discharge loss and inverter loss both apply |
| PV → load/export | DC → shared inverter → AC | Uses inverter capacity that could otherwise support battery discharge |
| Wind → load | Direct AC | Reduces the load remaining for PV and battery |
| Grid → load | AC | Supplies the deficit after renewable and battery dispatch |

Grid charging of the battery is not implemented by the renewable_first controller. Battery discharge is directed to remaining load; there is no deliberate battery-to-grid arbitrage path.

### 1.2 Brief explanation of generation and load

The PV module normally converts horizontal irradiance to array-plane irradiance using solar geometry, Erbs decomposition and HDKR transposition, then calculates DC generation from rated capacity, derating and cell-temperature correction. Measured array-plane irradiance can bypass transposition. The battery receives only the PV surplus remaining after PV serves load through the inverter.

The active wind module adjusts 50 m wind speed to hub height, interpolates the turbine power curve, applies optional temperature-based density correction and multiplies configured loss factors. Wind serves AC load before PV and the battery. A separate wind_model_v2 exists but is not imported by the active simulator.

Load and resources are interval-average series with interval-start timestamps. Resampling preserves their time integrals. Multi-year resource input is reduced to repeated monthly mean hourly profiles; it does not preserve extended low-renewable spells. This matters when interpreting battery autonomy and sizing.

### 1.3 Where the battery calculation runs

run_project_simulation loads project settings and the selected DesignPoint. HybridSystemSimulator.run initializes the battery and loops through timesteps. Each loop computes generation, restricts temperature-accessible storage, calls the controller, restores protected energy, updates cycle damage and fade, and writes outputs. Constraints and economics then evaluate the resulting operating record.

## 2. Battery specification and input dictionary

### 2.1 Identification and sizing controls

The values below are class defaults from BatteryComponentConfig. They are not automatically the values of every saved project. Appendix A separately records project settings, including fields omitted from saved JSON and therefore supplied by class defaults.

| Configuration field | Class default | Meaning and operational use |
|---|---|---|
| enabled | true | Battery operation requires enabled, selected quantity > 0 and positive effective capacity |
| battery_model_name | Generic 1MWh Li-Ion | Descriptive name; does not select a chemistry-specific electrochemical solver |
| use_search_space | true | Selects search-space sizing mode in the project interface |
| quantity_options | [0, 5, 10] | Candidate numbers of battery strings for discrete search |
| optimizer_set_limits | false | Enables explicit optimizer bounds when use_search_space is false |
| optimizer_qty_min | 0 strings | Lower explicit continuous-optimizer count bound |
| optimizer_qty_max | 40 strings | Upper explicit continuous-optimizer count bound |

There is no string-size (batteries per string) field: nominal voltage, energy and charge/discharge currents are entered per string. The former `string_size` field, which was stored but never used in any calculation, was removed on 1 December 2026; older project files containing it still load.

The actual string count is DesignPoint.battery_quantity. A single run with no design supplied uses the maximum configured quantity option. An optimized design can select a different count. Record the actual DesignPoint rather than inferring a design from the model name or a UI label.

### 2.2 Electrical and energy specification

| Configuration field | Default and unit | Meaning and equation use |
|---|---|---|
| nominal_voltage_v | 600 V | Fixed voltage used for V × I power limits; no SOC-dependent voltage curve |
| nominal_capacity_kwh_per_string | 1000 kWh/string | Energy rating used with selected parallel string count |
| roundtrip_efficiency_pct | 90% | Internal battery charge/discharge efficiency product; split symmetrically |
| max_charge_current_a | 1670 A/string | Per-string charge current; scales with selected strings |
| max_discharge_current_a | 5000 A/string | Per-string discharge current; scales with selected strings |
| initial_state_of_charge_pct | 100% | Initial energy fraction of nominal bank capacity |
| minimum_state_of_charge_pct | 20% | Lower discharge reserve, applied to dispatch-accessible capacity |
| throughput_kwh | 3,000,000 kWh/string | Lifetime internal discharge energy allowance used for EFC aging and economic lifetime |

Power ratings derived from these defaults for one string are 1002 kW charge and 3000 kW discharge. These are battery DC terminal hardware limits. A smaller converter can prevent the AC load from receiving anything close to the battery's full discharge hardware capability.

### 2.3 Degradation and temperature specification

| Configuration field | Default and unit | Meaning and activation |
|---|---|---|
| replacement_degradation_limit_pct | 20 percentage points | Defines capacity-loss scale and SOH floor of 80%; does not trigger physical runtime replacement |
| calendar_fade_pct_per_year | 0 percentage points/year | Fixed calendar fade; 0 disables its contribution |
| arrhenius_ea_ev | 0 eV | Temperature acceleration of calendar fade; positive value requires a positive base calendar rate |
| temperature_reference_c | 25°C | Reference for normalized Arrhenius calendar rate |
| cycle_life_a | 0 full cycles | Positive value with positive beta activates DoD reversal-damage model; 0 selects EFC model |
| cycle_life_beta | 1.3 | Exponent in DoD cycle-life power law |
| consider_temperature_effects | false | Activates reversible accessible-energy restriction when temperature data exists |
| capacity_temp_d0 | 0.923 | Constant term of reversible temperature factor |
| capacity_temp_d1 | 0.00345 /°C | Linear term of reversible temperature factor |
| capacity_temp_d2 | −0.0000375 /°C² | Quadratic term of reversible temperature factor |

Reversible temperature availability and temperature-accelerated calendar fade have separate activation conditions. Turning off consider_temperature_effects does not by itself turn off Arrhenius calendar aging.

### 2.4 Cost and service-life specification

| Configuration field | Class default | Meaning |
|---|---|---|
| capital_cost_per_string | 700,000 currency units/string | Initial battery bank capital cost rate |
| replacement_cost_per_string | 700,000 currency units/string | Cost used for future replacements and remaining-life salvage |
| om_cost_per_string_per_year | 10,000 currency units/string/year | Fixed annual battery O&M rate |
| lifetime_years | 15 years | Calendar service-life ceiling for economic replacement timing |

The currency is project-defined and must be consistent across battery, converter and grid inputs. No exchange-rate conversion is performed. Operating calendar fade and calendar service life are distinct parameters.

### 2.5 Configuration validation

The standard validator requires positive voltage, energy per string, charge/discharge currents and lifetime. Roundtrip efficiency must be > 0 and ≤ 100%; SOC values must lie in [0,100], and initial SOC must be at least minimum SOC. Quantity options must be nonempty and nonnegative; explicit bounds must be nonnegative and correctly ordered.

Lifetime throughput and costs must be nonnegative. RDL must lie in [0,100). Calendar fade, activation energy and cycle_life_a must be nonnegative. Positive activation energy requires positive calendar fade; positive cycle_life_a requires positive beta. Validation does not exhaustively reject every possible nonfinite coefficient or physically implausible temperature. A verifier should review manufacturer support for all nondefault coefficients.

## 3. Symbols, units and accounting boundaries

### 3.1 Variable register

| Symbol | Definition | Unit |
|---|---|---|
| t; Δt | Interval index; duration | index; h |
| n; Cₛ; C₀ | Selected strings; capacity/string; nominal bank capacity | count; kWh; kWh |
| Cₜ; Eₜ | Effective capacity; stored energy entering an operation | kWh |
| sₜ; smin; hₜ | SOC; minimum SOC; SOH | % |
| V; I꜀; Iᵈ | Nominal voltage; per-string charge and discharge currents | V; A; A |
| ηrt; η꜀; ηᵈ | Internal roundtrip, charge and discharge efficiencies | fraction |
| P꜀; Pᵈ | Battery terminal charge and discharge | kW DC |
| ηᵢ; ηᵣ; Cᵢ; Cᵣ | Inverter/rectifier efficiencies and directional capacities | fraction; kW AC |
| L; Ppv; Pw | Requested load; generated PV; generated wind | kW AC; kW DC; kW AC |
| Q; Qlife | Accumulated internal discharge; lifetime allowance | kWh |
| RDL; F | Allowed capacity loss; calculated capacity loss | percentage points |
| A; b; D | Cycle-life coefficient; exponent; cumulative cycle damage | cycles; fraction; fraction |
| T; Tref; Ea | Ambient/reference temperature; activation energy | °C, or K where stated; eV |
| N; r; ℓ | Project life; real discount fraction; economic component lifetime | years; fraction; years |

Subscripts identify a quantity's boundary or time, not a different unit. All powers in a minimum operation must be on the same AC/DC basis. Percentage inputs are divided by 100 before use as fractions, except aging rates expressed as capacity-loss percentage points.

### 3.2 Four boundaries that must remain distinct

| Boundary | Charge-side quantity | Discharge-side quantity |
|---|---|---|
| Internal stored energy | η꜀ P꜀ Δt added | Pᵈ Δt / ηᵈ removed |
| Battery DC terminals | P꜀ Δt received | Pᵈ Δt delivered |
| Converter AC side | Rectifier input for wind charging | ηᵢ Pᵈ Δt delivered by battery path |
| Annual reporting | Summed interval power × Δt | Internal throughput sums energy records directly |

Charge losses are terminal input minus internally stored energy. Discharge losses are internal withdrawal minus terminal delivery. Converter losses are separate. Combining these quantities without their boundary labels double-counts or omits losses.

## 4. Bank sizing, initialization and usable energy

### 4.1 Nominal bank and initial state

[B-01] C₀ = n Cₛ

[B-02] E₀ = C₀ «s₀¦100» ; h₀ = 100

Cₛ is nominal kWh/string; n is selected string count. The model treats the selected strings as parallel banks: total energy and total current increase with n while nominal voltage remains V. There is no additional series multiplier in these equations.

BatteryState stores energy as the authoritative state. When constructed without explicit stored energy, it derives E from C × SOC/100. When explicit E and positive C are supplied, it recalculates SOC from those values. The state also carries cumulative throughput, SOH and half-cycle tracking variables.

### 4.2 SOC, headroom and discharge reserve

[B-03] sₜ = «100 Eₜ¦Cₜ» ; Eₘᵢₙ = Cₜ «smin¦100»

[B-04] H꜀ = max(0, Cₜ − Eₜ) ; Hᵈ = max(0, Eₜ − Eₘᵢₙ)

H꜀ is additional internally storable energy. Hᵈ is internally removable energy above the SOC floor. These are kWh, not kW. In the temperature-enabled branch, C and E here refer to accessible dispatch state, as explained in Section 8.

At nominal temperature and 100% SOC, the initial maximum energy above minimum SOC is C₀(1 − smin/100). Actual available energy depends on present SOC and fade. The SOC floor prevents additional discharge; it does not add energy if a custom initial state is already below that floor.

### 4.3 Time resolution

[B-05] Δt = «simulation_time_step_minutes¦60» ; Energy = Power × Δt

The simulation requires positive finite Δt and aligned regular input timestamps. A 15-minute interval has Δt = 0.25 h. The current limit in kW does not increase when Δt decreases. The energy-limited kW can increase because the same removable energy is being delivered for a shorter interval.

## 5. Converter specification and calculation

### 5.1 Full converter input dictionary

| Configuration field | Class default | Meaning |
|---|---|---|
| enabled | true | Enables converter operation |
| converter_model_name | System Converter | Descriptive identifier |
| use_search_space | true | Discrete sizing selection |
| capacity_kw_options | [0, 1000] kW | Candidate inverter AC output ratings |
| optimizer_set_limits | false | Explicit optimizer-bound activation in optimizer mode |
| optimizer_kw_min; optimizer_kw_max | 0; 6000 kW | Explicit continuous sizing limits |
| inverter_efficiency_pct | 95% | Constant DC-to-AC efficiency |
| rectifier_relative_capacity_pct | 100% | Rectifier AC-input rating relative to inverter AC-output rating |
| rectifier_efficiency_pct | 95% | Constant AC-to-DC efficiency |
| inverter_lifetime_years | 15 years | Lifetime used for converter replacement/salvage |
| capital_cost_per_kw | 300 currency/kW | Initial converter cost rate |
| replacement_cost_per_kw | 300 currency/kW | Replacement and salvage cost basis |
| om_cost_per_kw_per_year | 0 currency/kW/year | Annual fixed O&M |

The model has no generator component. The former `parallel_with_ac_generator` option, which was stored but never changed dispatch, was removed on 1 December 2026; older project files containing it still load.

The standard validator requires positive efficiencies up to 100%, relative rectifier capacity between 0 and 100%, positive lifetime, nonnegative cost/capacity options and ordered nonnegative optimizer limits. The selected size comes from DesignPoint.converter_capacity_kw.

### 5.2 Directional ratings

[C-01] Cᵣ = Cᵢ «rectifier_relative_capacity_pct¦100»

Cᵢ limits AC output from the inverter; Cᵣ limits AC input to the rectifier. They are not both DC ratings. Efficiencies are converted from percent to fraction before calculation. The model applies constant efficiencies and separate remaining directional budgets; it does not model a unified apparent-power rating or switching interlock between directions.

### 5.3 Inversion: DC to AC

[C-02] Pᴰᶜ,used = min(Pᴰᶜ,request, «Cᵢ¦ηᵢ») ; Pᴬᶜ,out = ηᵢ Pᴰᶜ,used

[C-03] Pᵢ,loss = Pᴰᶜ,used − Pᴬᶜ,out ; Pᴰᶜ,clipped = Pᴰᶜ,request − Pᴰᶜ,used

Derivation: AC output is DC input multiplied by ηᵢ; enforcing AC output ≤ Cᵢ gives DC input ≤ Cᵢ/ηᵢ. Dispatch also limits the request to actual remaining load. A positive battery DC rating therefore does not guarantee that the inverter can deliver that power on AC.

PV-to-load, battery-to-load and PV-to-export all consume the same inverter AC-output allowance during the interval. After each conversion, its actual AC output is deducted from the remaining allowance. This prevents assigning the full nameplate converter to each path independently.

### 5.4 Rectification: AC to DC

[C-04] Pᴬᶜ,used = min(Pᴬᶜ,request, Cᵣ) ; Pᴰᶜ,out = ηᵣ Pᴬᶜ,used

[C-05] Pᵣ,loss = Pᴬᶜ,used − Pᴰᶜ,out

To supply a desired battery terminal charge P꜀ from wind, the AC requirement is P꜀/ηᵣ. The request is capped by available wind, remaining rectifier input capacity and battery charge acceptance. PV charges directly on DC and does not pass through this rectifier.

### 5.5 Combined path efficiencies

[C-06] ηPV→storage = η꜀ ; ηwind→storage = ηᵣ η꜀ ; ηstorage→load = ηᵈ ηᵢ

[C-07] ηPV→battery→load = ηrt ηᵢ ; ηwind→battery→load = ηᵣ ηrt ηᵢ

These are derived path indicators for constant efficiencies, sufficient capacity and matching stored-energy input/output, without fade clipping or a net change in inventory. They do not replace the engine's sequential dispatch calculations. Total inverter loss includes PV and battery conversions; total rectifier loss is separate from internal battery loss.

## 6. Charging, discharging and state update

### 6.1 Internal efficiency split

[B-06] ηrt = max(0.0001, «roundtrip_efficiency_pct¦100») ; η꜀ = ηᵈ = √ηrt

The square-root split makes η꜀ηᵈ equal the roundtrip fraction. A valid 90% roundtrip input gives approximately 94.8683% for each direction. The low-level helper does not cap ηrt above 1; standard component validation prevents such configuration values. The lower floor is a numerical guard.

### 6.2 Current-based hardware limits

[B-07] P꜀,max = «V I꜀ n¦1000» ; Pᵈ,max = «V Iᵈ n¦1000»

V × A is watts; division by 1000 yields kW. Currents are per string. Fade reduces C but these hardware ratings remain unchanged. There is no independent C-rate, current ramp, resistance or voltage-sag calculation in the active model.

### 6.3 Charge acceptance

[B-08] P꜀,space = «H꜀¦η꜀ Δt» ; P꜀ = min(Psurplus, P꜀,max, P꜀,space)

[B-09] ΔE꜀ = η꜀ P꜀ Δt ; Eafter_charge = Ebefore_charge + ΔE꜀

Derivation: storing H꜀ kWh requires H꜀/η꜀ kWh at the terminals. Dividing by Δt gives the allowable average charge kW. The smallest of source availability, current limit and energy headroom determines actual charging. Charge loss is (1 − η꜀)P꜀Δt.

PV and rectified wind share one interval-wide battery DC charge allowance, probed before charging. PV uses the allowance first. Wind receives only the unused allowance, with energy headroom checked again after PV charging. This avoids applying the full hardware current limit twice in the same interval.

### 6.4 Discharge availability

[B-10] Pᵈ,energy = «Hᵈ ηᵈ¦Δt» ; Pᵈ = min(Pdeficit,DC, Pᵈ,max, Pᵈ,energy)

[B-11] ΔEᵈ = «Pᵈ Δt¦ηᵈ» ; Eafter_discharge = Ebefore_discharge − ΔEᵈ

Only ηᵈ of internal withdrawal appears as terminal DC delivery. Inverting that relation gives the internal withdrawal PᵈΔt/ηᵈ. Dispatch first translates the remaining AC load and inverter capacity into a DC request, so inverter-limited power is not incorrectly removed from the battery.

### 6.5 Final operation state

[B-12] Eafter_dispatch = clamp(Ebefore_dispatch + ΣΔE꜀ − ΣΔEᵈ, 0, Cdispatch)

[B-13] safter_dispatch = «100 Eafter_dispatch¦Cdispatch»

At a single battery-helper invocation, positive surplus takes precedence over deficit, otherwise discharge is considered. Full dispatch invokes the helper sequentially and should not be described as enforcing a universal interval-wide no-charge-and-discharge constraint. The normal renewable-first paths usually avoid opposed actions, but the program has no explicit final mutual-exclusion assertion.

Battery disabled, zero selected strings or nonpositive effective capacity produces no active battery flow. No self-discharge term is subtracted by update_battery_state, despite older comments mentioning it. Do not insert one when reproducing an existing result.

## 7. Dispatch sequence and shared limits

### 7.1 Exact allocation order

| Order | Allocation | What limits the allocation |
|---|---|---|
| 1 | Wind → load | Available AC wind and requested load |
| 2 | PV → load | Remaining DC PV, AC load and shared inverter headroom |
| 3 | PV surplus → battery | Remaining PV, shared charge allowance, current and energy space |
| 4 | Wind surplus → battery | Remaining wind, rectifier capacity, remaining charge allowance and updated space |
| 5 | Battery → load | Remaining load, battery current/SOC and shared inverter headroom |
| 6 | Surplus → export/excess | Remaining converter capacity and grid sale capacity |
| 7 | Grid → deficit/unmet load | Grid import permission/capacity |

The controller is deterministic renewable_first. It does not forecast future deficits, save energy for peak tariffs, compare grid prices against battery wear, or optimize an hourly charging schedule.

### 7.2 Battery AC-load request

[D-01] Pᵈ,request = min(Pᵈ,available, «Lremaining¦ηᵢ», «Cᵢ,remaining¦ηᵢ»)

Pᵈ,available is a probe using the ordinary battery SOC/current/energy limits. The converter is probed before committed discharge and then run using actual delivered DC. Both battery and converter reports therefore refer to the same committed flow.

### 7.3 Wind charge request

[D-02] Pwind→rectifier = min(Pw,remaining, Cᵣ,remaining, «P꜀,remaining¦ηᵣ»)

Here P꜀,remaining includes both the unused shared allowance and updated energy-space acceptance. Losses are assigned to the rectifier and battery at their respective boundaries. Source and capacity balances are updated after every allocation.

### 7.4 Grid connection and excess

Grid import is the smaller of remaining load and permitted purchase capacity. Grid export is the smaller of available AC surplus and permitted sale capacity. Remaining surplus is excess; excess includes unconverted DC PV clipping as well as unused AC energy. It is therefore a mixed-boundary accounting total, not battery-storable energy automatically available after all losses.

The code may convert remaining PV before finding that AC export cannot be accepted. Consequently it can report inverter losses on subsequently rejected AC surplus. This behavior matters when reconciling system loss totals but does not indicate that the battery received that energy.

## 8. Temperature-dependent accessible energy

### 8.1 Reversible capacity factor

[T-01] fT = clamp(d₀ + d₁ T + d₂ T², 0.01, 1)

T is ambient °C from resources. The coefficients are capacity_temp_d0, capacity_temp_d1 and capacity_temp_d2. The factor cannot create above-rated capacity or become nonpositive. This correction is used when the battery is enabled, consider_temperature_effects is true and temperature is available.

### 8.2 Protected energy and accessible state

[T-02] Eprotected = min(Eₜ, Cₜ(1 − fT))

[T-03] Edispatch = Eₜ − Eprotected ; Cdispatch = Cₜ − Eprotected

[T-04] Erestored = Eafter_dispatch + Eprotected

The implementation protects a bottom reserve of stored energy, runs dispatch on the remaining energy and capacity, then restores the protected energy. Permanent effective capacity remains Cₜ until fade is applied. Because protected energy is capped by present E, Cdispatch is not always simply CₜfT at low SOC.

Minimum SOC is applied to Cdispatch. The thermal restriction is reversible: warming can release protected energy. It is not a physical discharge, converter loss or lifetime-throughput contribution. The temperature factor itself changes availability, although the changed operating sequence can alter throughput and aging indirectly.

### 8.3 Reporting and temperature assumptions

After fade, the simulator writes battery_temperature_unavailable_kwh as the smaller of post-fade stored energy and post-fade C(1 − fT). A reserve check uses that reported protected amount. The model uses ambient temperature as a proxy for battery temperature; no cell thermal state, HVAC load or thermal lag is solved. Missing temperature skips reversible correction rather than synthesizing a battery temperature.

## 9. Throughput, cycling and capacity degradation

### 9.1 Throughput convention

[A-01] Qstep = ΔEᵈ = «Pᵈ Δt¦ηᵈ» ; Qnew = Qold + Qstep

Only internal energy actively removed by discharge increments throughput. Charging, converter losses, thermal restriction and fade clipping do not. The configured allowance throughput_kwh is per string on this same internal-discharge basis. Datasheet terminal-discharge allowances must be converted before comparison; two-way throughput must not be used unchanged.

### 9.2 EFC cycle-fade model

[A-02] EFC = «Q¦C₀» ; EFC_EOL = «Qlife,string¦Cₛ»

[A-03] kfade = «RDL¦EFC_EOL» ; Fcycle = kfade EFC

EFC means equivalent full cycles in the implementation's internal-withdrawal convention. One EFC removes one nominal bank capacity from storage. RDL is percentage points; kfade is percentage points per EFC. Both bank capacity and total lifetime allowance scale with string count, so n cancels in the calibration of kfade.

The simulator enables this path only when the battery and positive nominal capacity, RDL and lifetime allowance support it, and the DoD model is inactive. Zero allowance disables the calibrated EFC fade rather than forcing immediate failure.

### 9.3 Alternative DoD-dependent half-cycle damage

[A-04] DoD = «|sreversal − sstart|¦100» ; Ncycles(DoD) = A DoD⁻ᵇ

[A-05] ΔD = «0.5 DoDᵇ¦A» ; Dnew = Dold + ΔD ; FDoD = RDL Dnew

A is cycle_life_a, the fitted full cycles at 100% DoD; b is cycle_life_beta. At direction reversal, the code closes the previous charge/discharge half-cycle using pre-dispatch SOC as its endpoint. The factor 0.5 assigns half of full-cycle damage. Idle intervals leave the cycle open. DoD ≤ 10⁻⁶ is ignored for damage.

On the first active interval, tracking starts at its pre-dispatch SOC. Direction is charge if reported charge is positive, otherwise discharge if reported discharge is positive. The final open half-cycle is not flushed at simulation end. This is a simple reversal-based Miner-rule model, not full rainflow counting. It replaces EFC fade when A > 0 and b > 0.

### 9.4 Calendar aging and Arrhenius acceleration

[A-06] Fcalendar = ratecalendar × «elapsed_hours¦8760»

The fixed rate is in capacity-loss percentage points per year. The elapsed duration at interval t includes that interval. When activation energy > 0, base calendar rate > 0 and resource temperature exists, use the normalized temperature-dependent rate:

[A-07] rate(T) = rateref exp{«Ea¦kB» [«1¦Tref,K» − «1¦TK»]}

[A-08] Fcalendar = Σ rate(Tₜ) «Δt¦8760»

TK = T + 273.15; Tref,K = temperature_reference_c + 273.15; kB = 8.617333 × 10⁻⁵ eV/K. At T = Tref the exponential is 1. Nonpositive absolute temperatures return the base rate in the helper; no thermal solver is present. Without the activation conditions, fixed calendar aging is used.

### 9.5 Dominant fade and SOH floor

[A-09] Fdominant = max(Fcycle, Fcalendar, FDoD)

[A-10] hnew = max(100 − RDL, min(100, 100 − Fdominant))

[A-11] Cnew = C₀ «hnew¦100»

Fade contributions compete by maximum; they are not added. This is a model approximation. The configured RDL defines the lower modeled SOH. With RDL = 0 the floor is 100%, so no permanent capacity loss is produced even if calendar or DoD damage variables increase. If all fade contributions are disabled or zero, apply_capacity_fade returns the state unchanged.

### 9.6 Stored-energy preservation after fade

[A-12] Enew = min(Ebefore_fade, Cnew) ; Eadjustment = Ebefore_fade − Enew

[A-13] snew = «100 Enew¦Cnew»

Stored energy is preserved unless it exceeds the new capacity. Excess is clipped and separately recorded; it does not increment throughput. Lower capacity can increase SOC even without charging. Fade runs after dispatch, so each timestep output contains the post-fade state.

Reaching the SOH floor or lifetime-throughput allowance does not reset runtime capacity, cumulative throughput or damage. No physical replacement event is simulated. The economics evaluator independently projects replacement expenditure, as explained in Section 12.

### 9.7 Per-interval aging order

1. Save pre-dispatch SOC; obtain ambient temperature.
2. Restrict accessible energy if reversible temperature effects are enabled.
3. Dispatch actual charging/discharge and increment internal throughput.
4. Restore protected energy and full permanently degraded capacity basis.
5. Detect completed half-cycle at a direction reversal if DoD model is enabled.
6. Accumulate fixed/Arrhenius calendar fade and calculate cycle fade.
7. Apply dominant fade, SOH floor and stored-energy clipping.
8. Write post-fade energy, capacity, SOC, SOH and adjustment to the timestep record.

## 10. Renewable attribution, reserve and feasibility

### 10.1 Renewable energy discharged from the battery

The renewable bucket starts at zero because the origin of initial stored energy is unknown. Net internally stored PV and wind charging adds to the bucket.

[R-01] Brenew ← Brenew + ΔErenewable_charge ; αrenew = min(1, «Brenew¦ΔEᵈ»)

[R-02] Erenewable_battery→load = Pbattery,AC Δt αrenew

[R-03] Brenew ← max(0, Brenew − ΔEᵈ αrenew)

The discharge fraction is evaluated only when positive internal withdrawal and positive AC delivery exist. The bucket is consumed before unknown-origin initial energy, rather than using a proportional perfect-mixing rule. It is not explicitly reduced when capacity fade clips stored energy; this is a limitation when interpreting renewable attribution in faded-battery runs.

[R-04] frenewable = min(1, «Erenewable_direct + Erenewable_battery→load¦Eserved»)

Erenewable_direct sums wind-to-load and PV-to-load AC energy. Served-load zero returns fraction zero. This effective renewable fraction is used for constraints and differs from a formula based only on grid purchases.

### 10.2 Battery reserve capability

Reserve is evaluated after simulation using the end-of-interval post-fade state. Subtract the reported thermal-protected energy and probe accessible storage for additional DC power sustainable for one Δt.

[R-05] Hhardware = max(0, Pᵈ,max − Pᵈ,actual)

[R-06] Hinverter = max(0, Cᵢ − max(Pinverter,AC,total, Pbattery,AC))

[R-07] Rbattery = min(Hinverter, ηᵢ min(Pprobe,DC, Hhardware))

Pprobe,DC includes SOC, internal efficiency, accessible energy and Δt limits. Current discharge already uses hardware; total converter output already uses inverter headroom. Reserve power cannot reuse those occupied ratings.

### 10.3 System reserve and shortage

[R-08] Rrequired = aL L + apeak Lpeak + aPV Ppv + aW Pw

[R-09] Ravailable = Rbattery + Rgrid ; Rshort = max(0, Rrequired − Ravailable)

[R-10] Eshortage = Eunmet + Σ Rshort Δt ; shortage_pct = «100 Eshortage¦Eload»

Default coefficients are 10% of current load, 0% of annual peak, 80% of recorded PV DC and 50% of wind AC. Grid reserve is unused purchase headroom, or 10¹² kW for an enabled grid with unspecified purchase capacity. The grid reserve helper does not separately honor a custom allow_import=False override.

Feasibility requires energy-balance pass, shortage within the project allowance and effective renewable fraction at least its minimum. Zero load yields shortage percentage zero. Reserve shortfall is included in shortage, so all-interval reserve pass is diagnostic rather than an additional feasibility gate. reserve_shortfall_hours counts intervals; multiply by Δt for hours.

Reserve is not held back by redispatching the battery. It is a post-run capability assessment and uses an interval-long sustain requirement rather than a separately specified ancillary-service response duration.

## 11. Output fields and energy reconciliation

### 11.1 Battery and converter output dictionary

| Timestep field | Unit / boundary | Interpretation |
|---|---|---|
| battery_charge_kw | kW DC terminal input | Combined actual PV/wind charge; multiply by Δt for terminal energy |
| battery_discharge_dc_kw | kW DC terminal output | Delivered before inverter loss |
| battery_discharge_kw | kW AC | Delivered by battery after inverter |
| battery_internal_discharge_kwh | kWh internal | Already interval energy; do not multiply by Δt again |
| battery_stored_energy_kwh | kWh internal | End-of-interval energy after protected-energy restoration and fade |
| effective_capacity_kwh | kWh | Post-fade permanent capacity, before any next-interval thermal restriction |
| battery_soc_pct | % | Post-fade stored energy divided by effective capacity |
| soh_pct | % | Post-fade health relative to initial nominal bank capacity |
| battery_temperature_unavailable_kwh | kWh | Reported post-fade temperature-protected energy |
| battery_degradation_energy_adjustment_kwh | kWh | Stored-energy clipping caused by reduced capacity |
| inverter_input_dc_kw | kW DC | All inverter DC input, including PV and battery |
| inverter_output_ac_kw | kW AC | All inverter AC output, including PV and battery |
| rectifier_input_ac_kw | kW AC | Wind AC processed for charging in present dispatch |
| rectifier_output_dc_kw | kW DC | Accepted DC charging from rectifier |
| inverter_loss_kw; rectifier_loss_kw | kW | Conversion losses at actual flow |

BatteryState additionally carries cumulative_throughput_kwh, cumulative_cycle_damage, half_cycle_soc_pct and half_cycle_direction. These are not all exposed directly as standard timestep CSV columns. BatteryChargeDischargeResult's local battery_discharge_kw means DC output, whereas DispatchResult and exported timestep battery_discharge_kw mean AC output. Read a field in its owning class context.

### 11.2 Internal battery reconciliation

[V-01] Eend − Estart = Σ(η꜀ P꜀ Δt) − Σ(«Pᵈ Δt¦ηᵈ») − Σ Eadjustment

This identity covers normal initialized operation across intervals with restored protected energy. Thermal restriction does not add a permanent loss. Use actual committed flows; account for any external/custom state changes separately. It provides a battery-state check distinct from system electrical balance.

[V-02] Echarge,loss = Σ(1 − η꜀)P꜀Δt ; Edischarge,loss = Σ(«1¦ηᵈ» − 1)PᵈΔt

These loss totals can be derived from records, but the standard summary has no dedicated internal battery-loss fields. Annual measured charge energy and discharge energy need not satisfy a simple ratio of ηrt because initial/final inventory and fade adjustments can differ.

### 11.3 Electrical-boundary balance

[V-03] Ppv + Pw + Pgrid,import + Pᵈ = Pserved + P꜀ + Pgrid,export + Pexcess + Pᵢ,loss + Pᵣ,loss

This mixes AC and DC terminal boundaries with explicit converter losses and excess accounting. Internal battery losses are outside the electrical-boundary equation; adding them to its right-hand side would double-count relative to terminal flows.

The implemented validator requires |left − right| ≤ 10⁻⁶ kW per interval, and finite nonnegative values for every checked power/loss. Annual cancellation does not excuse failing individual rows. A nonempty passing electrical balance is part of feasibility.

### 11.4 Annual and state summary

[V-04] Efield = Σ Pfield Δt ; Qannual = Σ battery_internal_discharge_kwh

The summary separately reports total battery terminal charge, DC discharge, AC discharge and internal throughput. Final/min/max SOC use post-fade timestep records; the initial state before the first record is excluded from those extrema. Final SOH and minimum effective capacity are also record-derived.

Current summaries declare battery_throughput_basis = internal_discharge_energy. Older saved artifacts can lack this marker and may use a different throughput basis. Verify the generating code before using historical throughput values to infer lifetime.

## 12. BESS and converter economics

### 12.1 Annual basis and discount assumptions

The economic evaluator treats the simulation's energy/throughput totals as annual. For intended lifecycle economics, use a complete representative year. It does not automatically annualize a short sample or rerun every future year with replacements and increasing age.

[E-01] r = «max(0, ireal,pct)¦100» ; ireal,pct = «inom,pct − inflation_pct¦1 + inflation_pct/100»

The Fisher conversion is used by the project-assumption loader for positive inflation; otherwise nominal rate is used directly. Explicit EconomicAssumptions can provide a real rate. Project-life and component-life helpers impose minimum one-year economic lifetimes.

[E-02] CRF = «r(1 + r)ᴺ¦(1 + r)ᴺ − 1» ; AF = «1¦CRF»

At r = 0, CRF = 1/N and AF = N. AF discounts a uniform annual cost to the present; CRF converts a present cost into an equivalent annual payment.

### 12.2 Battery and converter costs

[E-03] CapitalB = n cB,capital ; ReplacementB = n cB,replacement ; OMB = n cB,OM

[E-04] CapitalC = Cᵢ cC,capital ; ReplacementC = Cᵢ cC,replacement ; OMC = Cᵢ cC,OM

Battery costs scale with strings, converter costs with selected inverter kW. The converter is shared by PV and BESS; the current engine does not allocate its cost specifically to battery-delivered kWh. A battery-only cost of storage cannot be inferred by relabeling the total-system LCOE.

### 12.3 Economic battery service life

[E-05] Qlife,bank = n Qlife,string ; ℓthroughput = «Qlife,bank¦Qannual»

[E-06] ℓB = max(1, min(ℓcalendar, ℓthroughput))

Zero/missing positive throughput allowance or zero annual withdrawal falls back to calendar service life. Economic lifetime is at least one year. Multiplying the per-string allowance by n is essential because annual withdrawal covers the bank. Converter lifetime is inverter_lifetime_years.

Economic battery lifetime does not use the time when simulated DoD damage or Arrhenius SOH reaches a threshold. It also does not reset runtime SOC, health or throughput at projected replacement dates. This separation must be accepted explicitly during model verification.

### 12.4 Replacement years and salvage

For either battery or converter component j, with lifetime ℓⱼ and project life N:

[E-07] mⱼ = ceil(«N¦ℓⱼ») − 1 ; PVreplacement,ⱼ = Σₖ₌₁…ₘ «Replacementⱼ¦(1 + r)^(k ℓⱼ)»

Only replacements strictly before N are charged. Fractional replacement years are allowed. No replacement is charged exactly at project end.

[E-08] ℓremaining,ⱼ = (mⱼ + 1)ℓⱼ − N

[E-09] PVsalvage,ⱼ = «Replacementⱼ (ℓremaining,ⱼ / ℓⱼ)¦(1 + r)ᴺ»

Salvage uses the replacement cost, not original capital cost, and is zero for nonpositive remaining life or cost. It is straight-line remaining-service-life value discounted from project end.

[E-10] NPCⱼ = Capitalⱼ + PVreplacement,ⱼ + OMⱼ AF − PVsalvage,ⱼ

### 12.5 Relationship to overall system economics

[E-11] Gridannual = Eimport cbuy − Eexport csell

[E-12] NPCsystem = Σcomponent NPCⱼ + Gridannual AF

[E-13] AnnualizedCost = NPCsystem CRF ; LCOE = «AnnualizedCost¦Eserved + Eexport»

System components include PV, wind, battery and converter. The battery affects NPC through capital/O&M, replacement lifetime, imports/exports and converter interaction. LCOE includes exported energy and export revenue; it is a whole-system indicator. A denominator ≤ 10⁻⁹ returns 0 in code, which should be treated as a degenerate reporting fallback.

## 13. Battery sizing in optimization

### 13.1 Design variables and feasibility

The battery variable is an integer string count; converter kW is a separate variable. A large bank can remain power-limited by the converter. Discrete candidate generation rejects positive battery or PV with zero converter. Each accepted candidate runs the same dispatch, constraints and economics described here.

Discrete results prioritize successful runs and feasibility, then lower NPC, lower LCOE, lower shortage and higher renewable fraction. InSolare differential evolution searches continuous PV/converter sizes with integer battery/wind counts and minimizes feasible system NPC. It is a bounded numerical heuristic, not proof of global optimality.

### 13.2 Automatic battery upper bound

[O-01] Cusable,string = Cₛ(1 − smin/100)

[O-02] nmax = max(20, int[«2.5(Eload/365)¦Cusable,string»] + 5)

This is a search-bound heuristic based on approximately 2.5 average load days, not a physical autonomy guarantee. Explicit configured bounds take precedence in the appropriate optimizer mode. Disabled battery is fixed at zero. Minimum SOC of 100% makes the automatic denominator zero; explicit limits or corrected inputs are needed.

The default DE implementation uses seed 42, up to 50 generations and a population multiplier of 15. It can expand nonexplicit upper bounds by 1.5 when the candidate is within 5% of an upper bound, up to two expansion rounds. Record actual bounds, feasibility and convergence when reporting a selected BESS size.

## 14. Worked verification examples

### 14.1 Common example specification

The following examples are illustrative and use a deliberately small bank for transparent arithmetic. They are not saved simulation results. Sections 14.2–14.4 share the parameters below; later examples state their own inputs.

| Parameter | Example value |
|---|---:|
| Strings and energy per string | 2 × 100 kWh |
| Nominal bank capacity | 200 kWh |
| Voltage and per-string current | 500 V; 100 A charge/discharge |
| Battery hardware power | 100 kW charge; 100 kW discharge |
| Internal roundtrip efficiency | 81%, so η꜀ = ηᵈ = 0.9 |
| Initial SOC and minimum SOC | 50%; 20% |
| Timestep | 15 minutes = 0.25 h |
| Inverter / rectifier | 96% / 95% efficiency |

### 14.2 Charging followed by discharge

Initial stored energy is 200 × 0.50 = 100 kWh, and minimum energy is 200 × 0.20 = 40 kWh. Charge hardware rating is 500 × 100 × 2 / 1000 = 100 kW.

For 80 kW PV surplus, space-limited input is (200 − 100)/(0.9 × 0.25) = 444.444 kW. Actual charge is min(80,100,444.444) = 80 kW. Terminal input energy is 20 kWh; stored increase is 18 kWh; internal charge loss is 2 kWh. End energy is 118 kWh and SOC is 59%.

Next interval, request 60 kW DC discharge. Available energy is 118 − 40 = 78 kWh and energy-limited terminal power is 78 × 0.9 / 0.25 = 280.8 kW. Actual discharge is 60 kW. DC delivery is 15 kWh; internal withdrawal is 15/0.9 = 16.666667 kWh; discharge loss is 1.666667 kWh.

End energy is 101.333333 kWh; SOC is 50.666667%. AC output is 60 × 0.96 = 57.6 kW, giving 14.4 kWh and 0.6 kWh inverter loss. Lifetime throughput increases by 16.666667 kWh, not 15 kWh or 14.4 kWh.

Reconciliation: 100 + 18 − 16.666667 = 101.333333 kWh. The two intervals do not form an inventory-neutral full cycle, so AC output / initial charge energy is not a roundtrip-efficiency measurement.

### 14.3 Shared charge-current example

Assume enough space and a combined 100 kW terminal charge limit. PV surplus first charges at 80 kW. Wind can then use only 20 kW of remaining DC allowance. With 95% rectification, wind AC request is 20/0.95 = 21.052632 kW. Rectifier loss is 1.052632 kW and total stored increase is 100 × 0.25 × 0.9 = 22.5 kWh.

Applying a fresh 100 kW limit independently to wind would violate the shared current allowance. The implemented dispatch subtracts PV charging before requesting wind charging.

### 14.4 Shared inverter and complete electrical balance

Use a separate one-hour interval with load 100 kW, wind 30 kW AC, PV 50 kW DC, inverter efficiency 0.96 and inverter capacity 60 kW AC. Assume sufficient battery energy and DC hardware power; grid is available.

Wind supplies 30 kW. PV supplies 48 kW AC using 50 kW DC, leaving load 22 kW and inverter capacity 12 kW AC. The battery can supply only 12/0.96 = 12.5 kW DC through that remaining inverter capacity; it delivers 12 kW AC. Grid import supplies the final 10 kW. Internal battery withdrawal with ηᵈ = 0.9 is 13.888889 kWh.

Inverter input is 50 + 12.5 = 62.5 kW DC; output is 60 kW AC; loss is 2.5 kW. Supply-side electrical balance is PV 50 + wind 30 + battery DC 12.5 + grid 10 = 102.5 kW. Uses are served load 100 + inverter loss 2.5 = 102.5 kW. Battery internal loss is excluded from that terminal-boundary equation.

### 14.5 Reversible temperature availability

With C = 200 kWh, E = 100 kWh, T = 0°C and default coefficients, fT = 0.923. Protected energy is min(100,200 × 0.077) = 15.4 kWh. Accessible energy is 84.6 kWh and accessible capacity is 184.6 kWh. At minimum SOC 20%, accessible minimum energy is 36.92 kWh, so internal discharge availability is 47.68 kWh.

If no charge or discharge occurs, restoring protected energy returns E to 100 kWh and permanent C remains 200 kWh. The 15.4 kWh restriction is not a loss. At 25°C the same polynomial gives 0.9858125; at 45°C it gives 1.0023125 and is clamped to 1. These are recalculated values, not rounded estimates copied from source comments.

### 14.6 EFC, DoD and calendar fade

EFC example: Cₛ = 100 kWh, n = 2, Qlife,string = 100,000 kWh and RDL = 20. EFC_EOL = 1000 and kfade = 0.02 percentage points/EFC. At bank internal throughput Q = 20,000 kWh, EFC = 100 and Fcycle = 2 percentage points.

If calendar fade is 3 points, dominant fade is max(2,3,0) = 3, SOH = 97% and capacity = 194 kWh. With 198 kWh stored before fade, 4 kWh is clipped, recorded as adjustment, and SOC becomes 100%. No physical replacement occurs.

Alternative DoD example: A = 750 cycles, b = 1.3, and a completed half-cycle from 80% to 30% SOC gives DoD = 0.5. Ncycles = 750 × 0.5⁻¹·³ = approximately 1846.716620 cycles. Half-cycle damage is approximately 0.000270750799. At RDL = 20, that increment maps to 0.005415016 capacity-loss points. EFC fade is disabled when this alternative is active.

Calendar example at reference temperature: base rate 2 points/year, T = Tref and Δt = 1 h. Arrhenius factor is 1 and the step adds 2/8760 = 0.0002283105 points. At another temperature use Kelvin values in A-07 before integrating the rate.

### 14.7 Battery reserve example

Assume accessible end energy 80 kWh, capacity 200 kWh, minimum SOC 20%, ηᵈ = 0.9 and Δt = 0.25 h. Probe energy limit is (80 − 40) × 0.9 / 0.25 = 144 kW DC; with 100 kW hardware, the probe returns 100 kW.

If current DC discharge is 20 kW, remaining hardware is 80 kW. If total inverter capacity is 100 kW AC and actual output 70 kW AC, inverter headroom is 30 kW AC. Additional battery reserve is min(30,0.96 × min(100,80)) = 30 kW AC.

### 14.8 Economic lifetime, replacement and salvage

Illustrative battery: two strings, allowance 100,000 kWh/string, annual internal withdrawal 20,000 kWh and calendar life 15 years. Throughput life is 200,000/20,000 = 10 years; effective economic life is 10 years.

Use N = 25 years and r = 5%, capital cost 50,000/string, replacement cost 40,000/string and O&M 1,000/string/year. Bank capital is 100,000; replacement cost 80,000; annual O&M 2,000. Replacements occur at years 10 and 20. Remaining life at year 25 is 5 years, so undiscounted salvage is 80,000 × 5/10 = 40,000.

Battery NPC = 100,000 + 80,000/(1.05)¹⁰ + 80,000/(1.05)²⁰ + 2,000 AF − 40,000/(1.05)²⁵. Appendix C gives independently calculated numerical totals, including converter costs under a separately stated converter specification. No grid bill is included in this battery component subtotal.

## 15. Implementation assumptions and review findings

### 15.1 Modeled capabilities and boundaries

| Topic | Implemented behavior | Review implication |
|---|---|---|
| Electrochemical representation | Lumped energy store with fixed voltage/current limits | Does not establish cell-level design or protection performance |
| Usable capacity | SOC, temperature reserve and permanent fade | Distinguish all three when checking autonomy |
| Power delivery | Current limit plus inverter and remaining load | kWh sizing alone cannot establish AC power capability |
| Internal efficiency | Constant symmetric square-root split | No SOC-, C-rate- or temperature-dependent efficiency map |
| Lifetime throughput | Internal discharge only | Manufacturer allowance must use matching units and boundary |
| Cycle damage | EFC or reversal-based DoD model | DoD path is not full rainflow; last open cycle is not closed |
| Aging combination | Maximum of competing fade mechanisms | Not an additive chemistry-calibrated degradation law |
| EOL action | SOH floor, no state replacement | Economic replacements do not restore simulated energy capacity |
| Thermal effects | Ambient proxy and reversible bottom reserve | No pack thermal dynamics, HVAC or temperature safety model |
| Reserve | Post-run incremental capability check | Dispatch does not actively preserve that reserve |
| Converter | Constant efficiency, separate directional budgets | No part-load curve, switching interlock or shared kVA limit |
| Initial/final energy | Configured initial SOC, free final SOC | No enforced cyclic year-end SOC; check inventory bias |
| Renewable attribution | Bucket-first discharge, initial energy unknown | Fade clipping is not deducted from renewable bucket |
| Economics | One annual operating record repeated | No full lifetime dispatch with physical replacements |

### 15.2 Stored fields that do not add active physics

Battery model name is descriptive. PV MPPT configuration (hidden in the dashboard since 1 December 2026) does not introduce an additional battery DC/DC loss in this dispatch chain. The unused battery `string_size` and converter `parallel_with_ac_generator` fields were removed from the model on 1 December 2026. No self-discharge, balancing draw, BMS/HVAC auxiliary load, resistance, voltage sag, fault current, reactive power or protection coordination calculation is implemented here.

These are implementation boundaries, not conclusions about a real manufacturer's BESS. Nameplate, operating-window and safety settings must be checked against the equipment specification separately.

### 15.3 Source comments versus executable behavior

Some comments describe future features or general HOMER behavior more broadly than the executable code. For this document, executable update functions govern the equations. Examples include comments mentioning self-discharge without an implemented subtraction, descriptions suggesting replacement at an SOH limit while the simulator merely floors SOH, and approximate temperature examples with rounding differences.

The document does not independently validate standards or literature claims found in comments. Repository HOMER comparison notes are historical evidence for specific cases; they are not a fresh benchmark or validation of every BESS feature.

## 16. Reviewer acceptance procedure and code register

### 16.1 Minimum review package

Retain the code revision and source hashes, project.json, components.json, load/resource CSVs, actual DesignPoint, timestep, dispatch strategy, constraints and economic assumptions. Saved outputs can predate current inputs. A matching project name is not sufficient evidence of a matching calculation snapshot.

### 16.2 Sequential verification checklist

| Check | Acceptance evidence |
|---|---|
| Input and units | Selected strings, per-string energy/current, voltage, efficiencies, SOC and cost units agree with the approved specification |
| Capacity and current | B-01–B-07 reproduce nominal bank energy and DC power ratings from per-string values × string count |
| Charge acceptance | Source, shared current allowance and energy space reproduce committed charging |
| Discharge and converter | DC withdrawal is consistent with actual AC delivery and remaining inverter rating |
| Internal state | V-01 reconciles every interval and the whole simulated period, including clipping |
| Temperature | Protected energy is restored without invented loss or throughput |
| Aging | Correct model activation, damage increments, dominant fade, floor and post-fade SOC |
| Throughput | Summary equals internal discharge sum; allowance uses the same basis |
| Reserve and constraints | End-state headroom, interval sustain duration, shortage and renewable minimum reproduce feasibility |
| Economics | Bank-scaled allowance, annual throughput, replacement years, salvage and component NPC agree |
| Optimization | Selected design is feasible, within recorded bounds, and convergence is reported accurately |

### 16.3 Equation-to-code register

| Equation group | Implementation | Existing relevant checks |
|---|---|---|
| B-01–05 | simulator.py::run; BatteryState.__post_init__ | test_battery_component.py; test_simulator_time_step.py |
| B-06–13 | battery_soc.py::_split_roundtrip_efficiency; update_battery_state | test_battery_energy_accounting.py; test_battery_throughput_accounting.py |
| C-01–07 | converter_model.py::get_inverter_capacity_kw; get_rectifier_capacity_kw; convert_dc_to_ac; convert_ac_to_dc | test_converter_model.py; test_converter_component.py |
| D-01–02; shared limits | dispatch.py::run_dispatch_step; _probe_max_battery_charge_kw; _probe_max_battery_discharge_kw | test_battery_shared_charge_limit.py; test_regression_fixes.py |
| T-01–04 | battery_soc.py::compute_temperature_correction_factor; simulator.py::run | test_battery_energy_accounting.py |
| A-01–13 | battery_soc.py::apply_capacity_fade; accumulate_cycle_damage; compute_arrhenius_calendar_rate; simulator.py::run | test_battery_energy_accounting.py; test_regression_fixes.py |
| R-01–04 | simulator.py::run; _build_summary | test_homer_alignment.py |
| R-05–10 | constraints.py::_battery_additional_reserve_ac_kw; _evaluate_operating_reserve; evaluate_candidate_constraints | test_optimization_constraints_battery.py; test_constraints_optimizer.py |
| V-01–04 | energy_balance.py::validate_energy_balance; simulator.py::_build_summary; results.py | test_battery_energy_accounting.py; test_production_feasibility_guards.py |
| E-01–13 | economics/evaluator.py::evaluate_candidate_economics; _battery_lifetime_years; _replacement_present_value; _salvage_present_value | test_economics_optimizer.py; test_battery_throughput_accounting.py |
| O-01–02 | candidate_generator.py::generate_design_candidates; insolare_optimizer.py::_auto_derive_bounds | test_optimizer.py; inspect optimizer bounds and final feasibility |

All simulation filenames above are under core/simulation unless the table identifies economics or optimization. Appendix B records full paths, function line numbers and hashes. Listed tests identify relevant existing checks; their names alone are not a claim of execution or complete model coverage.

### 16.4 Sign-off record

Project and selected design: ________________________________________

Input snapshot / source revision: ___________________________________

Electrical and energy calculations checked by / date: __________________

Temperature and aging assumptions accepted by / date: _________________

Reserve, economics and sizing checked by / date: ______________________

Open observations / disposition: ____________________________________
