## Appendix A. Project configuration and worked reference design

These settings were read from saved project configurations on 26 October 2026. They are input snapshots, not newly run results. Note (1 December 2026): the battery `string_size` and converter `parallel_with_ac_generator` fields shown below have since been removed from the model and project files; they never affected any calculation, so the values and results in this appendix are unchanged. The compact bank values below use each enabled component's maximum configured option, which is the single-run fallback selection. They do not identify a previously optimized or saved design.

| Project | Battery enabled / max option | Nominal bank, kWh | Internal roundtrip, % | Converter max option, kW AC |
|---|---|---:|---:|---:|
| anantapur_hybrid_test | true / 20 | 20000 | 90 | 6000 |
| bhuj_hybrid_test | true / 20 | 20000 | 90 | 6000 |
| dhule | true / 6 | 6000 | 90 | 3500 |
| dhule_15min | true / 6 | 6000 | 90 | 3500 |
| karnataka_wind_generation | false / 0 | 0 | 90 | 0 |

### A.1 Dhule: full battery and converter settings

Dhule is used as a concrete reference because the repository already documents that hybrid case. It is not assumed to be the only project of interest. Saved JSON values below override class defaults; an omitted field is explicitly marked inherited. The full method in Sections 1–16 applies to other projects as well.

### A.1.1 Battery settings

| Field | Value | Source |
|---|---|---|
| enabled | true | Saved components.json |
| use_search_space | true | Saved components.json |
| battery_model_name | Generic 1 MWh Li-Ion BESS | Saved components.json |
| quantity_options | [2, 4, 6] | Saved components.json |
| optimizer_qty_min | 0 | Saved components.json |
| optimizer_qty_max | 40 | Saved components.json |
| optimizer_set_limits | false | Saved components.json |
| nominal_voltage_v | 600.0 | Saved components.json |
| nominal_capacity_kwh_per_string | 1000.0 | Saved components.json |
| roundtrip_efficiency_pct | 90.0 | Saved components.json |
| max_charge_current_a | 1670.0 | Saved components.json |
| max_discharge_current_a | 5000.0 | Saved components.json |
| string_size | 1 | Saved components.json (field removed from the model on 1 December 2026; it was never used in calculations) |
| initial_state_of_charge_pct | 50.0 | Saved components.json |
| minimum_state_of_charge_pct | 20.0 | Saved components.json |
| throughput_kwh | 3000000.0 | Saved components.json |
| replacement_degradation_limit_pct | 0.0 | Saved components.json |
| calendar_fade_pct_per_year | 0.0 | Saved components.json |
| arrhenius_ea_ev | 0.0 | Saved components.json |
| temperature_reference_c | 25.0 | Saved components.json |
| cycle_life_a | 0.0 | Saved components.json |
| cycle_life_beta | 1.3 | Saved components.json |
| consider_temperature_effects | false | Saved components.json |
| capacity_temp_d0 | 0.923 | Saved components.json |
| capacity_temp_d1 | 0.00345 | Saved components.json |
| capacity_temp_d2 | -3.75E-05 | Saved components.json |
| capital_cost_per_string | 7000000.0 | Saved components.json |
| replacement_cost_per_string | 5500000.0 | Saved components.json |
| om_cost_per_string_per_year | 120000.0 | Saved components.json |
| lifetime_years | 15 | Saved components.json |

### A.1.2 Converter settings

| Field | Value | Source |
|---|---|---|
| enabled | true | Saved components.json |
| use_search_space | true | Saved components.json |
| converter_model_name | System Converter | Saved components.json |
| capacity_kw_options | [1500.0, 2500.0, 3500.0] | Saved components.json |
| optimizer_kw_min | 0.0 | Saved components.json |
| optimizer_kw_max | 6000.0 | Saved components.json |
| optimizer_set_limits | false | Saved components.json |
| capital_cost_per_kw | 7000.0 | Saved components.json |
| replacement_cost_per_kw | 5000.0 | Saved components.json |
| om_cost_per_kw_per_year | 100.0 | Saved components.json |
| inverter_lifetime_years | 15 | Saved components.json |
| inverter_efficiency_pct | 95.0 | Saved components.json |
| rectifier_relative_capacity_pct | 100.0 | Saved components.json |
| rectifier_efficiency_pct | 95.0 | Saved components.json |
| parallel_with_ac_generator | false | Saved components.json (field removed from the model on 1 December 2026; no generator component exists) |

### A.2 Dhule fallback-design derivation

This is an input-derived example, not a simulation or reconstruction of an optimized result. Maximum option selection gives 6 strings and 3500 kW inverter AC capacity. Nominal energy = 6 × 1000.0 = 6000 kWh. Initial stored energy = 3000 kWh. Nominal energy above the SOC floor at 100% SOC = 4800 kWh. One-way internal efficiency = 0.948683298.

Battery charge hardware limit = 6012 kW DC; discharge hardware limit = 18000 kW DC. The 3500 kW AC inverter is shared with PV, so actual battery AC power may be much lower than the DC current rating. Project timestep = 60 minutes; dispatch = renewable_first.

A physical autonomy estimate must also account for actual SOC, accessible capacity, discharge efficiency, load profile and converter headroom. Dividing bank kWh by load kW alone omits these constraints.

## Appendix B. Source provenance and lookup register

Git HEAD at document generation: 14fe99225ac24f4897783b039070d82f3382a258

Hashes identify the working-tree files actually inspected. Line references are lookup aids for this snapshot. Local source changes can exist beyond Git HEAD.

### core/components/battery.py

SHA-256: 456A58A63EDD6627D9FD3F6C5690277B8D3173C1C7DC854C64B4A8A7943377C2
- Line 32: class BatteryComponentConfig:
- Line 251: def _validate_non_negative_int_list(values: list[int], name: str) -> None:
- Line 267: def validate_battery_component(battery: BatteryComponentConfig) -> None:

### core/components/converter.py

SHA-256: 3C020BEC48E636F047E009179DEC015E4FE099A23C739E60D49D7A0FD17C73D3
- Line 33: class ConverterComponentConfig:
- Line 109: def _validate_non_negative_float_list(values: list[float], name: str) -> None:
- Line 125: def validate_converter_component(converter: ConverterComponentConfig) -> None:

### core/components/config.py

SHA-256: E54D62C86EEC41AD6E682FE5A4195605A2A3B4722F6CCFE6DE7BE835844D4F10
- Line 60: class ComponentsConfig:
- Line 78: def components_file_path(project_folder: str | Path) -> Path:
- Line 89: def validate_components_config(cfg: ComponentsConfig) -> None:
- Line 104: def components_to_dict(cfg: ComponentsConfig) -> Dict[str, Any]:
- Line 112: def components_from_dict(data: Dict[str, Any]) -> ComponentsConfig:
- Line 164: def save_components(cfg: ComponentsConfig, project_folder: str | Path) -> Path:
- Line 181: def load_components(project_folder: str | Path) -> ComponentsConfig:

### core/simulation/battery_soc.py

SHA-256: 855B432F3F3AA521B0FFACCB148B0A4FEF6BFA4AC29B78F9BF154C3BE5FCAB36
- Line 12: class BatteryState:
- Line 81: def __post_init__(self) -> None:
- Line 93: class BatteryChargeDischargeResult:
- Line 113: def apply_capacity_fade(
- Line 209: def compute_arrhenius_calendar_rate(
- Line 279: def compute_temperature_correction_factor(
- Line 316: def accumulate_cycle_damage(
- Line 445: def _split_roundtrip_efficiency(roundtrip_efficiency_pct: float) -> tuple[float, float]:
- Line 465: def _compute_charge_power_limit_kw(
- Line 489: def _compute_discharge_power_limit_kw(
- Line 513: def update_battery_state(

### core/simulation/converter_model.py

SHA-256: 3FD76506AFA90F88754A7219E4A12C4AB0EE9F8B75AC471F8BF8EC01C5DFD01B
- Line 44: class ConverterFlowResult:
- Line 71: def _safe_float(value: Any, default: float = 0.0) -> float:
- Line 80: def _clamp_non_negative(value: float) -> float:
- Line 84: def _clamp_efficiency(value: float) -> float:
- Line 96: def _percent_to_fraction(percent_value: float) -> float:
- Line 104: def get_inverter_capacity_kw(
- Line 123: def get_rectifier_capacity_kw(
- Line 159: def get_inverter_efficiency(
- Line 185: def get_rectifier_efficiency(
- Line 214: def convert_dc_to_ac(
- Line 285: def convert_ac_to_dc(

### core/simulation/dispatch.py

SHA-256: EDA17240C39C8A256339165D5F4A26FA6F5A1D1141538D121FBE643824739A51
- Line 27: class DispatchResult:
- Line 94: def _safe_getattr(obj: Any, name: str, default: Any) -> Any:
- Line 99: def _stored_energy_from_soc_pct(
- Line 114: def _probe_max_battery_charge_kw(
- Line 146: def _probe_max_battery_discharge_kw(
- Line 177: def _apply_battery_charge(
- Line 228: def _apply_battery_discharge(
- Line 282: def run_dispatch_step(

### core/simulation/simulator.py

SHA-256: F3F8A8C8D18806E15820DE8414AD30E2B66CFE3A5A5780E03ECDBAC32C448AFB
- Line 40: class SimulationInputs:                            # This dataclass holds all the inputs needed to run a hybrid sys
- Line 52: class HybridSystemSimulator:                        # Take all the system inputs and simulate the hybrid renewable-
- Line 53: def __init__(self, inputs: SimulationInputs):
- Line 56: def run(self) -> SimulationResults:
- Line 385: def _get_step_timestamp(
- Line 397: def _get_load_kw(self, load_df: pd.DataFrame, step_index: int) -> float:
- Line 404: def _get_pv_kw(
- Line 433: def _get_wind_kw(
- Line 485: def _build_summary(

### core/simulation/results.py

SHA-256: 281FB37619E5DFE7F3E2863E62F78543A798C61F6353E97A5811B733B8230540
- Line 8: class SimulationTimestepRecord:
- Line 57: def hour_index(self) -> int:
- Line 62: class HourlySimulationRecord(SimulationTimestepRecord):
- Line 65: def __init__(
- Line 91: class SimulationSummary:
- Line 147: class SimulationResults:
- Line 151: def __init__(
- Line 172: def hourly_records(self) -> list[SimulationTimestepRecord]:
- Line 177: def hourly_records(self, value: list[SimulationTimestepRecord]) -> None:
- Line 180: def to_dataframe(self) -> pd.DataFrame:

### core/simulation/energy_balance.py

SHA-256: F35BC93B3FC9476B2F937AF44FFFBF5EF446C908E635EC9D96747095356AC2F2
- Line 13: class EnergyBalanceCheckResult:
- Line 22: def build_energy_balance_dataframe(
- Line 106: def validate_energy_balance(
- Line 144: def get_failed_energy_balance_rows(

### core/simulation/run_project_simulation.py

SHA-256: CCE45D1FF1D8C92515483E1802234E7730EAB0C6F8C200EB1BAF4471540EAF2C
- Line 26: def _to_simulation_year(resource_df: pd.DataFrame) -> pd.DataFrame:
- Line 67: def _get_project_dir(project_name: str) -> Path:
- Line 74: def _ensure_outputs_dir(project_name: str) -> Path:
- Line 81: def _project_dispatch_strategy(project) -> str:
- Line 85: def _get_timezone_offset_hours(tz_name: str) -> float:
- Line 96: def _build_default_design_point(components) -> DesignPoint:
- Line 132: def _validate_matching_timestamps(
- Line 169: def load_project_simulation_inputs(
- Line 232: def save_simulation_outputs(
- Line 254: def run_project_simulation(

### core/controller/engine.py

SHA-256: 983C92CBC0A56BE2B64539874342C0E5E693E1A213AE677D4541124F1D1DF883
- Line 17: def run_controller_step(

### core/controller/renewable_first.py

SHA-256: 2ABB4F80A839923D43831F26C6A6BC0B8A1B00EAB200AD95D6F6EA3B20BEDE59
- Line 14: def run_renewable_first_step(

### core/optimization/constraints.py

SHA-256: C4C58BD9EE475A7F908730BD2D90958C0B7B148A3B5223E3593C7B0C9D12D318
- Line 19: class OptimizationConstraints:
- Line 33: class ConstraintEvaluation:
- Line 52: def _safe_non_negative(value: float) -> float:
- Line 56: def build_default_constraints_for_project(project_name: str) -> OptimizationConstraints:
- Line 80: def _grid_reserve_headroom_kw(record, grid_config) -> float:
- Line 92: def _battery_additional_reserve_ac_kw(
- Line 140: def _evaluate_operating_reserve(
- Line 219: def evaluate_candidate_constraints(

### core/optimization/candidate_generator.py

SHA-256: 16D3BF76FE3F04E134C0292A23F19BCBF6D5B891F63751933E7B5856E405BDA1
- Line 11: class CandidateGenerationResult:
- Line 21: def _unique_sorted_float_options(values: list[float]) -> list[float]:
- Line 26: def _unique_sorted_int_options(values: list[int]) -> list[int]:
- Line 31: def _get_pv_options(components: ComponentsConfig) -> list[float]:
- Line 37: def _get_wind_options(components: ComponentsConfig) -> list[int]:
- Line 43: def _get_battery_options(components: ComponentsConfig) -> list[int]:
- Line 49: def _get_converter_options(components: ComponentsConfig) -> list[float]:
- Line 55: def _is_obviously_invalid_candidate(candidate: DesignPoint) -> bool:
- Line 73: def generate_design_candidates(

### core/optimization/insolare_optimizer.py

SHA-256: 1D663EFF1091235AEDB08DC6426F2D94D3057D17D035D7415B9738ECD09A3327
- Line 66: def _insolare_worker_init(
- Line 84: def _insolare_objective(x: np.ndarray) -> float:
- Line 174: class InsolareOptimizerBounds:
- Line 187: class InsolareOptimizerConfig:
- Line 207: class InsolareOptimizerResult:
- Line 233: def _auto_derive_bounds(base_inputs, config: InsolareOptimizerConfig) -> InsolareOptimizerBounds:
- Line 311: def _compute_infeasibility_floor(
- Line 343: def _binding_bound_indices(
- Line 356: def _explicit_upper_bound_mask(base_inputs) -> list[bool]:
- Line 371: def _expand_bounds(
- Line 388: def _evaluate_optimal_in_main_process(
- Line 444: def run_insolare_optimizer(
- Line 532: def _de_callback(xk, convergence):
- Line 637: def save_insolare_optimizer_outputs(result: InsolareOptimizerResult) -> tuple[Path, Path]:
- Line 713: def load_insolare_optimizer_outputs(project_name: str):

### core/economics/evaluator.py

SHA-256: 91E996DA6C851F8A634212025B50DC2DB4404C09719EB83717232B05116B126C
- Line 17: class EconomicAssumptions:
- Line 25: class ComponentCostBreakdown:
- Line 33: def total_npc(self) -> float:
- Line 38: class EconomicEvaluation:
- Line 65: def _safe_float(value: Any, default: float = 0.0) -> float:
- Line 74: def _first_numeric_attr(obj: Any, names: list[str], default: float = 0.0) -> float:
- Line 90: def _capital_recovery_factor(real_discount_rate_pct: float, project_life_years: float) -> float:
- Line 103: def _annuity_factor(real_discount_rate_pct: float, project_life_years: float) -> float:
- Line 111: def _replacement_present_value(
- Line 140: def _salvage_present_value(
- Line 178: def _build_default_assumptions_for_project(
- Line 266: def build_default_economic_assumptions_for_project(
- Line 277: def _pv_capital_cost(components: ComponentsConfig, design: DesignPoint) -> float:
- Line 286: def _wind_capital_cost(components: ComponentsConfig, design: DesignPoint) -> float:
- Line 295: def _battery_capital_cost(components: ComponentsConfig, design: DesignPoint) -> float:
- Line 304: def _converter_capital_cost(components: ComponentsConfig, design: DesignPoint) -> float:
- Line 317: def _pv_total_replacement_cost(components: ComponentsConfig, design: DesignPoint) -> float:
- Line 326: def _wind_total_replacement_cost(components: ComponentsConfig, design: DesignPoint) -> float:
- Line 335: def _battery_total_replacement_cost(components: ComponentsConfig, design: DesignPoint) -> float:
- Line 344: def _converter_total_replacement_cost(components: ComponentsConfig, design: DesignPoint) -> float:
- Line 357: def _pv_lifetime_years(components: ComponentsConfig) -> float:
- Line 361: def _wind_lifetime_years(components: ComponentsConfig) -> float:
- Line 365: def _battery_lifetime_years(
- Line 421: def _converter_lifetime_years(components: ComponentsConfig) -> float:
- Line 433: def _pv_fixed_om_cost(components: ComponentsConfig, design: DesignPoint) -> float:
- Line 442: def _wind_fixed_om_cost(components: ComponentsConfig, design: DesignPoint) -> float:
- Line 451: def _battery_fixed_om_cost(components: ComponentsConfig, design: DesignPoint) -> float:
- Line 460: def _converter_fixed_om_cost(components: ComponentsConfig, design: DesignPoint) -> float:
- Line 473: def evaluate_candidate_economics(

### projects/dhule/project.json

SHA-256: A7AE54F889530F1365BA4366320AFB7007374CABDCD420DFBA116874C2C85583

### projects/dhule/components.json

SHA-256: 4DF0620C4950776B0E0AEB3053F6DE3D4D2F61824ED40114CC5FF81EDD71CC39

## Appendix C. Independently recalculated arithmetic and verification status

The table recalculates the illustrative examples with PowerShell/.NET independently of the engine. The converter economic example uses 100 kW AC, capital 300/kW, replacement 250/kW, annual O&M 10/kW and lifetime 15 years, with N = 25 and r = 5%. It has one replacement at year 15 and 5/15 remaining life at project end. These assumptions are illustrative, not Dhule project values.

| Check | Recalculated value |
|---|---:|
| B-07: example battery hardware limit, kW | 100.000000000000 |
| B-09: stored energy after charge, kWh | 118.000000000000 |
| B-11: internal withdrawal, kWh | 16.666666666667 |
| B-13: final SOC after subsequent discharge, % | 50.666666666667 |
| C-06: AC discharge energy, kWh | 14.400000000000 |
| D-02: wind AC request for 20 kW DC, kW | 21.052631578947 |
| V-03: shared-inverter example mismatch, kW | 0.000000000000 |
| T-01: temperature factor at 0 C | 0.923000000000 |
| T-01: temperature factor at 25 C | 0.985812500000 |
| T-01: raw temperature factor at 45 C | 1.002312500000 |
| T-03: accessible discharge energy example, kWh | 47.680000000000 |
| A-04: full cycles at 50% DoD | 1846.716620017370 |
| A-05: one completed half-cycle damage | 0.000270750799 |
| A-05: DoD capacity fade increment, percentage points | 0.005415015976 |
| A-08: one-hour reference calendar fade, points | 0.000228310502 |
| E-02: 25-year annuity factor at 5% | 14.093944566045 |
| E-07: battery replacements present value | 79264.218913100800 |
| E-09: battery salvage present value | 11812.110867910500 |
| E-10: battery component NPC | 195639.997177280000 |
| E-07: converter replacement present value | 12025.427452274200 |
| E-09: converter salvage present value | 2460.856430814680 |
| E-10: converter component NPC | 53658.515587504300 |
| Battery + shared converter NPC, illustrative subtotal | 249298.512764784000 |

Verification status: source logic and configuration fields inspected; example arithmetic recalculated; Word package XML, equation numbering and field coverage checked by the document builder. Engine tests, a new project simulation and a fresh HOMER benchmark were not run for this documentation task. No rendered page-by-page visual inspection was performed. Existing engine code and saved project outputs were not modified.
