# Calculation inspection evidence

Inspection date: 22 October 2026. Note added 1 December 2026: the configuration snapshots below still show settings that have since been removed from the engine and project files — PV `use_clearness_index_cap` / `kt_max`, wind `maintenance`, battery `string_size` and converter `parallel_with_ac_generator`. All were off or unused, so no value or result in this appendix changes; see `docs/CHANGELOG.md`.

This appendix records source provenance, independent worked-example arithmetic and available saved-output inventory. It does not claim new engine execution or independent HOMER validation.

Git HEAD: 14fe99225ac24f4897783b039070d82f3382a258

Execution limitation: the project virtual-environment Python could not start because its referenced Python313 executable returned Access denied. The default Python launcher also did not launch a runtime. No engine tests or fresh project simulations were run. Worked-example arithmetic below was independently recalculated with PowerShell/.NET.

## Independently recalculated examples

| Quantity | Recalculated value |
|---|---:|
| PV cell temperature, C | 50.000000000 |
| PV DC output, kW | 648.000000000 |
| Wind net output, kW | 567.000000000 |
| Battery SOC after charge, percent | 59.000000000 |
| Battery SOC after discharge, percent | 50.666666667 |
| Dispatch balance mismatch, kW | 0.000000000 |
| CRF | 0.080242587 |
| Annuity factor | 12.462210343 |
| Replacement present value | 111367.483635512 |
| Salvage present value | 25125.965524867 |
| Net present cost | 12052986.619545800 |
| Annualized total | 967162.829727142 |
| LCOE | 3.022383843 |

## Source hashes and function locations

SHA-256 hashes identify the inspected working-tree files, including the separate wind v2 implementation. Function line numbers refer to this snapshot.

### core/components/battery.py

SHA-256: 456A58A63EDD6627D9FD3F6C5690277B8D3173C1C7DC854C64B4A8A7943377C2

- Line 32: class BatteryComponentConfig:
- Line 251: def _validate_non_negative_int_list(values: list[int], name: str) -> None:
- Line 267: def validate_battery_component(battery: BatteryComponentConfig) -> None:

### core/components/config.py

SHA-256: E54D62C86EEC41AD6E682FE5A4195605A2A3B4722F6CCFE6DE7BE835844D4F10

- Line 60: class ComponentsConfig:
- Line 78: def components_file_path(project_folder: str | Path) -> Path:
- Line 89: def validate_components_config(cfg: ComponentsConfig) -> None:
- Line 104: def components_to_dict(cfg: ComponentsConfig) -> Dict[str, Any]:
- Line 112: def components_from_dict(data: Dict[str, Any]) -> ComponentsConfig:
- Line 164: def save_components(cfg: ComponentsConfig, project_folder: str | Path) -> Path:
- Line 181: def load_components(project_folder: str | Path) -> ComponentsConfig:

### core/components/converter.py

SHA-256: 3C020BEC48E636F047E009179DEC015E4FE099A23C739E60D49D7A0FD17C73D3

- Line 33: class ConverterComponentConfig:
- Line 109: def _validate_non_negative_float_list(values: list[float], name: str) -> None:
- Line 125: def validate_converter_component(converter: ConverterComponentConfig) -> None:

### core/components/grid.py

SHA-256: E3C4DDBA97043C9BA0896EAFBD1FCD661DC51205E989902FDAF127B88C8407E1

- Line 41: class GridComponentConfig:
- Line 120: def validate_grid_component(grid: GridComponentConfig) -> None:

### core/components/pv.py

SHA-256: CE3784F60338951B4A6DC207C45A6D6419EDB3BAB4C9DCD23A4A1610E0FCD25C

- Line 33: class PVMPPTSettings:
- Line 63: class PVOrientationSettings:
- Line 102: class PVTemperatureSettings:
- Line 128: class PVComponentConfig:
- Line 178: def _validate_non_negative_list(values: list[float], name: str) -> None:
- Line 190: def validate_pv_mppt_settings(mppt: PVMPPTSettings) -> None:
- Line 213: def validate_pv_orientation_settings(orientation: PVOrientationSettings) -> None:
- Line 242: def validate_pv_temperature_settings(temp: PVTemperatureSettings) -> None:
- Line 256: def validate_pv_component(pv: PVComponentConfig) -> None:

### core/components/wind.py

SHA-256: B864BDD41B84024402E9B5B0322F74F6A477FD4A5AED107079B49D4FE53E3928

- Line 33: class WindPowerCurveSettings:
- Line 69: class WindLossSettings:
- Line 89: class WindMaintenanceSettings:
- Line 105: class WindComponentConfig:
- Line 160: def _validate_non_negative_float_list(values: list[float], name: str) -> None:
- Line 172: def _validate_non_negative_int_list(values: list[int], name: str) -> None:
- Line 184: def validate_wind_power_curve_settings(power_curve: WindPowerCurveSettings) -> None:
- Line 209: def validate_wind_loss_settings(losses: WindLossSettings) -> None:
- Line 228: def validate_wind_maintenance_settings(_maintenance: WindMaintenanceSettings) -> None:
- Line 239: def validate_wind_component(wind: WindComponentConfig) -> None:

### core/controller/__init__.py

SHA-256: 87EABF938195FE94A2E652FB1174413EAA5317CEA6139B22F54230A5A7B922E2


### core/controller/config.py

SHA-256: 6A7212818D682AC6594B8DBAD8EC038B7B85EEA8769D4A4BC91DA042038AB81C

- Line 20: def validate_dispatch_strategy(value: str) -> DispatchStrategy:

### core/controller/engine.py

SHA-256: 983C92CBC0A56BE2B64539874342C0E5E693E1A213AE677D4541124F1D1DF883

- Line 17: def run_controller_step(

### core/controller/renewable_first.py

SHA-256: 2ABB4F80A839923D43831F26C6A6BC0B8A1B00EAB200AD95D6F6EA3B20BEDE59

- Line 14: def run_renewable_first_step(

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

### core/load.py

SHA-256: 3F471A1DB6627C81532168A3CB185E7CFD4F48489C5E2FE802C02529B6821106

- Line 18: class LoadSummary:
- Line 27: class LoadGenerationSettings:
- Line 38: class LoadQualityMessage:
- Line 43: def project_inputs_dir(project_folder: str | Path) -> Path:
- Line 49: def load_generation_settings_file_path(project_folder: str | Path) -> Path:
- Line 53: def load_file_path(project_folder: str | Path) -> Path:
- Line 57: def default_monthly_profiles(default_kw: float) -> list[list[float]]:
- Line 75: def _parse_timestamp_series(
- Line 99: def _safe_parse_datetime(text_values: pd.Series, *, dayfirst: bool) -> pd.Series:
- Line 134: def _classify_columns(df: pd.DataFrame) -> dict[str, list[str]]:
- Line 216: def _auto_detect_load_columns(df: pd.DataFrame) -> pd.DataFrame:
- Line 269: def _name_score(col: str) -> int:
- Line 279: def standardize_load_dataframe(df: pd.DataFrame) -> pd.DataFrame:
- Line 315: def infer_time_step_hours(df: pd.DataFrame) -> float:
- Line 328: def annual_energy_kwh(df: pd.DataFrame) -> float:
- Line 333: def validate_hourly_load(
- Line 371: def resample_load_to_timestep(
- Line 395: def scale_load_to_annual_energy(
- Line 412: def summarize_load(df: pd.DataFrame) -> LoadSummary:
- Line 423: def monthly_load_summary(df: pd.DataFrame) -> pd.DataFrame:
- Line 452: def daily_load_summary(df: pd.DataFrame) -> pd.DataFrame:
- Line 481: def load_duration_summary(df: pd.DataFrame) -> pd.DataFrame:
- Line 504: def load_quality_messages(
- Line 587: def read_load_file(file_path: str | Path) -> pd.DataFrame:
- Line 606: def read_uploaded_load(uploaded_file: BinaryIO, filename: str) -> pd.DataFrame:
- Line 622: def create_constant_load(
- Line 660: def create_daily_profile_load(
- Line 703: def create_weekday_weekend_monthly_load(
- Line 751: def _validate_monthly_hourly_profiles(
- Line 772: def validate_load_generation_settings(settings: LoadGenerationSettings) -> None:
- Line 791: def load_generation_settings_to_dict(
- Line 810: def load_generation_settings_from_dict(data: dict[str, object]) -> LoadGenerationSettings:
- Line 825: def save_load_generation_settings(
- Line 841: def load_load_generation_settings(project_folder: str | Path) -> LoadGenerationSettings:
- Line 850: def create_weekday_weekend_monthly_profile_load(
- Line 884: def _variability_multiplier(percent: float) -> float:
- Line 929: def save_load(df: pd.DataFrame, project_folder: str | Path) -> Path:
- Line 951: def load_saved_load(project_folder: str | Path) -> pd.DataFrame:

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

### core/optimization/design_point.py

SHA-256: D4BD83B3BFCBB73029BF2B87A9033C4F05C5D0DBDD93560F0D27FFB67A69C77B

- Line 7: class DesignPoint:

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

### core/optimization/optimizer.py

SHA-256: 1210BFDC9903A965B8C8D71B4A9591DFF992CD5D9E16EF249D4B19D1207514B5

- Line 32: class CandidateSimulationResult:        #“For every candidate design I simulate, I need one box containing all its results.”
- Line 98: class OptimizationSweepResult:                                           #CandidateSimulationResult = results for one candidate
- Line 107: def to_dataframe(self) -> pd.DataFrame:
- Line 181: def top_n(self, n: int = 10) -> pd.DataFrame:
- Line 184: def best_solution_summary(self) -> dict[str, object]:
- Line 201: def _row_summary(row: pd.Series) -> dict[str, object]:
- Line 247: def _worker_init(
- Line 263: def _evaluate_candidate(task: tuple[int, object]) -> CandidateSimulationResult:
- Line 323: def _get_project_dir(project_name: str) -> Path:              #constructs the projects/<project_name> and verfies it it exits.
- Line 330: def _ensure_outputs_dir(project_name: str) -> Path:          #creates:projects/<project_name>/outputs/, if it doesn't already exist.
- Line 336: def _build_candidate_result(
- Line 402: def run_optimization_sweep(           # the master function which runs the optimization. read this function as Prepare the optimization, generate candidates, send them to workers, collect the results, save everything, return everything.
- Line 458: def save_optimization_sweep_outputs(

### core/project.py

SHA-256: 917352B2CC4922DA9FDE029F7BD5A66D95E7AF43BEEED9E4B3028B7E077EBD2D

- Line 12: class ProjectMeta:
- Line 23: class ProjectLocation:
- Line 30: class ProjectEconomics:
- Line 45: class ProjectLoadSettings:
- Line 50: class Project:
- Line 60: def validate_project(project: Project) -> None:
- Line 104: def project_to_dict(project: Project) -> Dict[str, Any]:
- Line 109: def project_from_dict(data: Dict[str, Any]) -> Project:
- Line 137: def slugify_project_name(name: str) -> str:
- Line 142: def project_file_path(folder: str | Path) -> Path:
- Line 146: def save_project(project: Project, folder: str | Path) -> Path:
- Line 155: def load_project(folder: str | Path) -> Project:

### core/resources.py

SHA-256: B3D2487237D7BB115A2F3E89C241D26BAB7B38C37AA0B25296D57B83C0676411

- Line 23: class ResourceSummary:
- Line 32: def project_inputs_dir(project_folder: str | Path) -> Path:
- Line 38: def resources_file_path(project_folder: str | Path) -> Path:
- Line 42: def validate_resources_dataframe(df: pd.DataFrame) -> pd.DataFrame:
- Line 80: def summarize_resources(df: pd.DataFrame) -> ResourceSummary:
- Line 92: def resample_resources_to_timestep(
- Line 116: def filter_resources_by_year(df: pd.DataFrame, start_year: int, end_year: int) -> pd.DataFrame:
- Line 130: def _clamp_hourly_year_range(start_year: int, end_year: int) -> tuple[int, int]:
- Line 145: def _year_chunks(start_year: int, end_year: int, chunk_years: int = 5) -> list[tuple[int, int]]:
- Line 157: def _fetch_nasa_power_chunk(
- Line 232: def fetch_nasa_power_resources(
- Line 305: def add_time_features(df: pd.DataFrame) -> pd.DataFrame:
- Line 320: def aggregate_resources(
- Line 367: def monthly_climatology(df: pd.DataFrame) -> pd.DataFrame:
- Line 381: def monthly_heatmap_table(
- Line 402: def monthly_boxplot_dataframe(
- Line 424: def save_resources(df: pd.DataFrame, project_folder: str | Path) -> Path:
- Line 435: def load_saved_resources(project_folder: str | Path) -> pd.DataFrame:
- Line 448: def _eot_homer_hours(n: int) -> float:
- Line 468: def _compute_g0_for_timestamp(
- Line 561: def _infer_time_step_hours(timestamps: pd.Series) -> float:
- Line 576: def add_clearness_index(

### core/simulation/__init__.py

SHA-256: 8F5C8E493151CDDD0072DFE3AB05700F74AE9E9A9AA75676E3345DB9C4EF92DA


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

### core/simulation/energy_balance.py

SHA-256: F35BC93B3FC9476B2F937AF44FFFBF5EF446C908E635EC9D96747095356AC2F2

- Line 13: class EnergyBalanceCheckResult:
- Line 22: def build_energy_balance_dataframe(
- Line 106: def validate_energy_balance(
- Line 144: def get_failed_energy_balance_rows(

### core/simulation/grid_model.py

SHA-256: D4AB80F878AB091517D6E0C789B7AAE7CDDD257DF317C166D37193933AAE02AD

- Line 46: class GridLimits:
- Line 58: class GridExportResult:
- Line 67: class GridImportResult:
- Line 79: def _safe_getattr(obj: Any, name: str, default: Any) -> Any:
- Line 87: def resolve_grid_limits(grid_config: Any) -> GridLimits:
- Line 130: def compute_grid_export(
- Line 171: def compute_grid_import(

### core/simulation/pv_model.py

SHA-256: FD425B6F784D4E8A5BC7FE0A302AFEB0FDE492A404F729DD28FB86A49C2296E6

- Line 55: class PVPowerResult:
- Line 73: def _safe_float(value: Any, default: float = 0.0) -> float:
- Line 83: def _clamp_non_negative(value: float) -> float:
- Line 87: def _percent_to_fraction(percent_value: float) -> float:
- Line 91: def _normalize_irradiance_to_kw_per_m2(irradiance_value: float) -> float:
- Line 102: def _extract_irradiance_from_row(row: pd.Series) -> float:
- Line 115: def _extract_ambient_temperature_from_row(row: pd.Series) -> float:
- Line 127: def _day_of_year(timestamp: pd.Timestamp) -> int:
- Line 131: def _homer_day_number(day_of_year: int) -> int:
- Line 144: def _solar_declination_deg(day_of_year: int) -> float:
- Line 150: def _equation_of_time_hours(day_of_year: int) -> float:
- Line 176: def _infer_time_step_hours_from_df(resource_df: pd.DataFrame) -> float:
- Line 193: def _solar_hour_angle_deg(
- Line 225: def _extraterrestrial_radiation_w_m2(day_of_year: int) -> float:
- Line 239: def _cos_zenith(lat_r: float, dec_r: float, omega_r: float) -> float:
- Line 245: def _cos_angle_of_incidence(
- Line 268: def _integrated_g0_h_w_m2(
- Line 326: def _erbs_diffuse_fraction(kt: float) -> float:
- Line 344: def _resolve_panel_angles(
- Line 376: def compute_poa_from_ghi(
- Line 494: def compute_cell_temperature_c(
- Line 527: def compute_temperature_correction_factor(
- Line 547: def compute_pv_power_output(
- Line 587: def compute_pv_power_for_timestep(
- Line 668: def compute_pv_power_from_resource_row(
- Line 759: def simulate_pv_timeseries(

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

### core/simulation/simulator.py

SHA-256: F3F8A8C8D18806E15820DE8414AD30E2B66CFE3A5A5780E03ECDBAC32C448AFB

- Line 40: class SimulationInputs:                            # This dataclass holds all the inputs needed to run a hybrid system simulation. It includes the load and resource data, component configurations, design point, time step, dispatch strategy, and optional geographic information.
- Line 52: class HybridSystemSimulator:                        # Take all the system inputs and simulate the hybrid renewable-energy system timestep by timestep.
- Line 53: def __init__(self, inputs: SimulationInputs):
- Line 56: def run(self) -> SimulationResults:
- Line 385: def _get_step_timestamp(
- Line 397: def _get_load_kw(self, load_df: pd.DataFrame, step_index: int) -> float:
- Line 404: def _get_pv_kw(
- Line 433: def _get_wind_kw(
- Line 485: def _build_summary(

### core/simulation/wind_model.py

SHA-256: 368137D73BD53FAC2C15F332C562CA2EF14F656BAF0E5D7958CC6B1EF23FF4D9

- Line 13: class WindPowerResult:
- Line 23: def _adjust_wind_speed_to_hub_height(
- Line 51: def _interpolate_power_from_curve(
- Line 139: def _compute_total_losses_pct(
- Line 177: def _compute_air_density_correction_factor(
- Line 198: def compute_wind_power_output(

### core/simulation/wind_model_v2/__init__.py

SHA-256: 96A4D814BC02A2BA09EBC7EFCBB8BDEB7A55AE6919CCB5721F16B61AC91DBB16


### core/simulation/wind_model_v2/wind_model_v2.py

SHA-256: C51621A26D025493DD1E144C61C334EFC7ED62FA64B8CCE541ADDA1D5A95B343

- Line 24: class WindPowerResultV2:
- Line 36: def _adjust_wind_speed_to_hub_height(
- Line 59: def _air_density_from_temperature(
- Line 71: def _density_correct_wind_speed(
- Line 100: def _interpolate_power_from_curve(
- Line 138: def _compute_total_losses_pct(
- Line 168: def compute_wind_power_output_v2(

### core/timeseries.py

SHA-256: BF30BA7A7E4F929ED0B5B8D0B1942DC56D933B84E9B9FF69139991CABD54C055

- Line 7: def resample_interval_averages(df: pd.DataFrame, target_minutes: int) -> pd.DataFrame:
- Line 49: def infer_step_minutes(index: pd.DatetimeIndex) -> float:
- Line 57: def resampled_end(

## Saved project outputs available for a case-specific review

These files are existing artifacts; their presence does not establish freshness or correspondence to current inputs. No existing outputs were modified. JSON summaries are reproduced below for traceability, with no claim that they were regenerated.

### anantapur_hybrid_test

Configuration snapshot: project.json; SHA-256 C4E4FC7178C079A3D5F6332A1AB44E1C197EA1438847676A243CABC3636D7786

```json
{
  "meta": {
    "name": "anantapur_hybrid_test",
    "author": "Shobhit Sharma",
    "description": "HOMER Pro comparison: Anantapur (Andhra Pradesh) PV-wind-battery-grid, constant 1,000 kW load",
    "currency_symbol": "\u20b9",
    "currency_name": "INR"
  },
  "location": {
    "lat": 14.6819,
    "lon": 77.6006,
    "timezone": "Asia/Kolkata"
  },
  "economics": {
    "nominal_discount_rate_pct": 10.0,
    "inflation_rate_pct": 6.0,
    "project_lifetime_years": 25,
    "annual_capacity_shortage": 0.0
  },
  "load": {
    "scaled_annual_energy_kwh": null
  },
  "version": "1.0",
  "simulation_time_step_minutes": 60,
  "dispatch_strategy": "renewable_first"
}
```

Configuration snapshot: components.json; SHA-256 A8F2371195F30DBC96F72B226792647E49EE9607DD63401F026A48D49A148027

```json
{
  "pv": {
    "enabled": true,
    "use_search_space": true,
    "capacity_kw_options": [
      0.0,
      5000.0,
      10000.0,
      15000.0
    ],
    "optimizer_kw_min": 0.0,
    "optimizer_kw_max": 15000.0,
    "optimizer_set_limits": false,
    "capital_cost_per_kw": 45000.0,
    "replacement_cost_per_kw": 30000.0,
    "om_cost_per_kw_per_year": 600.0,
    "lifetime_years": 25,
    "derating_factor": 0.8,
    "bus": "DC",
    "mppt": {
      "enabled": false,
      "lifetime_years": 15,
      "sizing_mode": "ratio",
      "pv_to_conv_ratio_options": [
        1.0
      ],
      "capacity_kw_options": [
        1.0
      ],
      "efficiency_pct": 95.0,
      "use_efficiency_table": false
    },
    "orientation": {
      "enabled": true,
      "ground_reflectance_pct": 20.0,
      "tracking_system": "no_tracking",
      "use_default_slope": false,
      "panel_slope_deg": 15.0,
      "use_default_azimuth": false,
      "panel_azimuth_deg": 0.0,
      "use_clearness_index_cap": false,
      "kt_max": 0.82
    },
    "temperature": {
      "enabled": true,
      "temperature_coefficient_pct_per_degC": -0.5,
      "nominal_operating_cell_temp_c": 47.0,
      "efficiency_stc_pct": 13.0
    }
  },
  "wind": {
    "enabled": true,
    "use_search_space": true,
    "optimizer_qty_min": 0,
    "optimizer_qty_max": 4,
    "optimizer_set_limits": false,
    "turbine_model_name": "Generic 1.5 MW",
    "rated_capacity_kw": 1500.0,
    "quantity_options": [
      0,
      2,
      4,
      6
    ],
    "capital_cost_per_turbine": 120000000.0,
    "replacement_cost_per_turbine": 90000000.0,
    "om_cost_per_turbine_per_year": 3000000.0,
    "lifetime_years": 20,
    "hub_height_m": 80.0,
    "consider_temperature_effects": true,
    "bus": "AC",
    "power_curve": {
      "enabled": true,
      "wind_speed_points_mps": [
        0.0,
        4.0,
        4.0,
        5.0,
        6.0,
        7.0,
        8.0,
        9.0,
        10.0,
        11.0,
        12.0,
        13.0,
        14.0,
        16.0,
        20.0,
        25.0,
        25.0
      ],
      "power_output_points_kw": [
        0.0,
        0.0,
        80.0,
        150.0,
        250.0,
        400.0,
        600.0,
        850.0,
        1150.0,
        1350.0,
        1450.0,
        1490.0,
        1500.0,
        1500.0,
        1500.0,
        1500.0,
        0.0
      ]
    },
    "losses": {
      "enabled": true,
      "availability_losses_pct": 0.0,
      "turbine_performance_losses_pct": 0.0,
      "environmental_losses_pct": 0.0,
      "other_losses_pct": 0.0,
      "wake_effects_losses_pct": 0.0,
      "electrical_losses_pct": 0.0,
      "curtailment_losses_pct": 0.0
    },
    "maintenance": {
      "enabled": false
    }
  },
  "battery": {
    "enabled": true,
    "use_search_space": true,
    "optimizer_qty_min": 0,
    "optimizer_qty_max": 40,
    "optimizer_set_limits": false,
    "battery_model_name": "Generic 1 MWh Li-Ion BESS",
    "quantity_options": [
      0,
      5,
      10,
      20
    ],
    "nominal_voltage_v": 600.0,
    "nominal_capacity_kwh_per_string": 1000.0,
    "roundtrip_efficiency_pct": 90.0,
    "max_charge_current_a": 1670.0,
    "max_discharge_current_a": 5000.0,
    "string_size": 1,
    "initial_state_of_charge_pct": 50.0,
    "minimum_state_of_charge_pct": 20.0,
    "throughput_kwh": 3000000.0,
    "replacement_degradation_limit_pct": 0.0,
    "calendar_fade_pct_per_year": 0.0,
    "arrhenius_ea_ev": 0.0,
    "temperature_reference_c": 25.0,
    "cycle_life_a": 0.0,
    "cycle_life_beta": 1.3,
    "consider_temperature_effects": false,
    "capacity_temp_d0": 0.923,
    "capacity_temp_d1": 0.00345,
    "capacity_temp_d2": -3.75e-05,
    "capital_cost_per_string": 7000000.0,
    "replacement_cost_per_string": 5500000.0,
    "om_cost_per_string_per_year": 120000.0,
    "lifetime_years": 15
  },
  "converter": {
    "enabled": true,
    "use_search_space": true,
    "optimizer_kw_min": 0.0,
    "optimizer_kw_max": 6000.0,
    "optimizer_set_limits": false,
    "converter_model_name": "System Converter",
    "capacity_kw_options": [
      3000.0,
      6000.0
    ],
    "capital_cost_per_kw": 7000.0,
    "replacement_cost_per_kw": 5000.0,
    "om_cost_per_kw_per_year": 100.0,
    "inverter_lifetime_years": 15,
    "inverter_efficiency_pct": 95.0,
    "rectifier_relative_capacity_pct": 100.0,
    "rectifier_efficiency_pct": 95.0,
    "parallel_with_ac_generator": false
  },
  "grid": {
    "enabled": true,
    "grid_power_price_per_kwh": 8.0,
    "grid_sellback_price_per_kwh": 3.0,
    "sale_capacity_kw": 5000.0,
    "purchase_capacity_kw": 999999.0,
    "net_metering_enabled": false,
    "co2_emissions_g_per_kwh": 632.0
  }
}
```

Configuration snapshot: load_generation.json; SHA-256 FB34149C06D141BA1EDEE339AB699B3F958174BF821D99B955DFD20DCBD2C189

```json
{
  "method": "weekday_weekend_monthly",
  "weekday_monthly_profiles_kw": [
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ]
  ],
  "weekend_monthly_profiles_kw": [
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ]
  ],
  "daily_variability_pct": 0.0,
  "timestep_variability_pct": 0.0,
  "random_seed": 42,
  "preserve_annual_energy": true
}
```
- Input load.csv; SHA-256 F47B101431CAF9B5D11740D71793BF80C1A6B2128FCFADD9B7DBCF53602F30F9
- Input resources.csv; SHA-256 505C70973E4991DAF854379F0F6347BFDA6804ADAAD8900653F61841A4BA581B
- optimization_candidate_summary.csv; 63922 bytes; SHA-256 9F3D13E3C28DA0B57B94E1CEDA1CD0C7EFE5B7C41819BEDB2616B604A7F414EB
- optimization_meta.json; 2967 bytes; SHA-256 8964C4D9086B0B8721C44DFCC7B3B5EA3BBEA55F6646A02C15C37C3A3F0DA53A

Saved output: optimization_meta.json

```json
{
    "project_name": "anantapur_hybrid_test",
    "constraints_used": {
        "max_annual_capacity_shortage_pct": 0.0,
        "min_renewable_fraction_pct": 0.0,
        "reserve_load_pct": 10.0,
        "reserve_annual_peak_pct": 0.0,
        "reserve_solar_pct": 80.0,
        "reserve_wind_pct": 50.0,
        "enforce_operating_reserve": true
    },
    "economic_assumptions_used": {
        "project_life_years": 25.0,
        "real_discount_rate_pct": 3.773584905660377,
        "grid_purchase_price_per_kwh": 8.0,
        "grid_export_price_per_kwh": 3.0
    },
    "total_raw_combinations": 128,
    "total_valid_candidates": 128,
    "total_filtered_out": 0,
    "successful_runs": 128,
    "failed_runs": 0,
    "feasible_candidates": 128,
    "best_solution_summary": {
        "project_name": "anantapur_hybrid_test",
        "total_candidates": 128,
        "successful_runs": 128,
        "failed_runs": 0,
        "feasible_candidates": 128,
        "best_feasible": {
            "candidate_id": 76,
            "pv_capacity_kw": 10000.0,
            "wind_quantity": 2,
            "battery_quantity": 5,
            "converter_capacity_kw": 6000.0,
            "is_feasible": true,
            "failure_reasons": "",
            "annual_capacity_shortage_pct": 1.3342954341613754e-17,
            "renewable_fraction_pct": 95.28707529416178,
            "net_present_cost": 552871512.7495363,
            "levelized_cost_of_energy": 1.7275913320674132,
            "annualized_total_cost": 34548522.97157151,
            "energy_balance_passes": true
        },
        "lowest_npc": {
            "candidate_id": 76,
            "pv_capacity_kw": 10000.0,
            "wind_quantity": 2,
            "battery_quantity": 5,
            "converter_capacity_kw": 6000.0,
            "is_feasible": true,
            "failure_reasons": "",
            "annual_capacity_shortage_pct": 1.3342954341613754e-17,
            "renewable_fraction_pct": 95.28707529416178,
            "net_present_cost": 552871512.7495363,
            "levelized_cost_of_energy": 1.7275913320674132,
            "annualized_total_cost": 34548522.97157151,
            "energy_balance_passes": true
        },
        "lowest_lcoe": {
            "candidate_id": 82,
            "pv_capacity_kw": 10000.0,
            "wind_quantity": 4,
            "battery_quantity": 0,
            "converter_capacity_kw": 6000.0,
            "is_feasible": true,
            "failure_reasons": "",
            "annual_capacity_shortage_pct": 2.920038640110001e-17,
            "renewable_fraction_pct": 95.20066687382068,
            "net_present_cost": 584553368.7772608,
            "levelized_cost_of_energy": 1.4172251014884483,
            "annualized_total_cost": 36528298.20960539,
            "energy_balance_passes": true
        }
    },
    "battery_throughput_basis": "internal_discharge_energy"
}
```

### bhuj_hybrid_test

Configuration snapshot: project.json; SHA-256 A3A87728A319430CA78C3C243B6DD945A304C2FF6023483D19AA333BB13D290E

```json
{
  "meta": {
    "name": "bhuj_hybrid_test",
    "author": "Shobhit Sharma",
    "description": "HOMER Pro comparison: Bhuj (Kutch) PV-wind-battery-grid, constant 1,000 kW load",
    "currency_symbol": "\u20b9",
    "currency_name": "INR"
  },
  "location": {
    "lat": 23.25,
    "lon": 69.67,
    "timezone": "Asia/Kolkata"
  },
  "economics": {
    "nominal_discount_rate_pct": 10.0,
    "inflation_rate_pct": 6.0,
    "project_lifetime_years": 25,
    "annual_capacity_shortage": 0.0
  },
  "load": {
    "scaled_annual_energy_kwh": null
  },
  "version": "1.0",
  "simulation_time_step_minutes": 60,
  "dispatch_strategy": "renewable_first"
}
```

Configuration snapshot: components.json; SHA-256 7F864BFD07AF19FF166969481019FC4452D5D1E8C2AB488EEB325870410FE57C

```json
{
  "pv": {
    "enabled": true,
    "use_search_space": true,
    "capacity_kw_options": [
      0.0,
      5000.0,
      10000.0,
      15000.0
    ],
    "optimizer_kw_min": 0.0,
    "optimizer_kw_max": 15000.0,
    "optimizer_set_limits": false,
    "capital_cost_per_kw": 45000.0,
    "replacement_cost_per_kw": 30000.0,
    "om_cost_per_kw_per_year": 600.0,
    "lifetime_years": 25,
    "derating_factor": 0.8,
    "bus": "DC",
    "mppt": {
      "enabled": false,
      "lifetime_years": 15,
      "sizing_mode": "ratio",
      "pv_to_conv_ratio_options": [
        1.0
      ],
      "capacity_kw_options": [
        1.0
      ],
      "efficiency_pct": 95.0,
      "use_efficiency_table": false
    },
    "orientation": {
      "enabled": true,
      "ground_reflectance_pct": 20.0,
      "tracking_system": "no_tracking",
      "use_default_slope": false,
      "panel_slope_deg": 20.0,
      "use_default_azimuth": false,
      "panel_azimuth_deg": 0.0,
      "use_clearness_index_cap": false,
      "kt_max": 0.82
    },
    "temperature": {
      "enabled": true,
      "temperature_coefficient_pct_per_degC": -0.5,
      "nominal_operating_cell_temp_c": 47.0,
      "efficiency_stc_pct": 13.0
    }
  },
  "wind": {
    "enabled": true,
    "use_search_space": true,
    "optimizer_qty_min": 0,
    "optimizer_qty_max": 4,
    "optimizer_set_limits": false,
    "turbine_model_name": "Generic 1.5 MW",
    "rated_capacity_kw": 1500.0,
    "quantity_options": [
      0,
      2,
      4,
      6
    ],
    "capital_cost_per_turbine": 120000000.0,
    "replacement_cost_per_turbine": 90000000.0,
    "om_cost_per_turbine_per_year": 3000000.0,
    "lifetime_years": 20,
    "hub_height_m": 80.0,
    "consider_temperature_effects": true,
    "bus": "AC",
    "power_curve": {
      "enabled": true,
      "wind_speed_points_mps": [
        0.0,
        4.0,
        4.0,
        5.0,
        6.0,
        7.0,
        8.0,
        9.0,
        10.0,
        11.0,
        12.0,
        13.0,
        14.0,
        16.0,
        20.0,
        25.0,
        25.0
      ],
      "power_output_points_kw": [
        0.0,
        0.0,
        80.0,
        150.0,
        250.0,
        400.0,
        600.0,
        850.0,
        1150.0,
        1350.0,
        1450.0,
        1490.0,
        1500.0,
        1500.0,
        1500.0,
        1500.0,
        0.0
      ]
    },
    "losses": {
      "enabled": true,
      "availability_losses_pct": 0.0,
      "turbine_performance_losses_pct": 0.0,
      "environmental_losses_pct": 0.0,
      "other_losses_pct": 0.0,
      "wake_effects_losses_pct": 0.0,
      "electrical_losses_pct": 0.0,
      "curtailment_losses_pct": 0.0
    },
    "maintenance": {
      "enabled": false
    }
  },
  "battery": {
    "enabled": true,
    "use_search_space": true,
    "optimizer_qty_min": 0,
    "optimizer_qty_max": 40,
    "optimizer_set_limits": false,
    "battery_model_name": "Generic 1 MWh Li-Ion BESS",
    "quantity_options": [
      0,
      5,
      10,
      20
    ],
    "nominal_voltage_v": 600.0,
    "nominal_capacity_kwh_per_string": 1000.0,
    "roundtrip_efficiency_pct": 90.0,
    "max_charge_current_a": 1670.0,
    "max_discharge_current_a": 5000.0,
    "string_size": 1,
    "initial_state_of_charge_pct": 50.0,
    "minimum_state_of_charge_pct": 20.0,
    "throughput_kwh": 3000000.0,
    "replacement_degradation_limit_pct": 0.0,
    "calendar_fade_pct_per_year": 0.0,
    "arrhenius_ea_ev": 0.0,
    "temperature_reference_c": 25.0,
    "cycle_life_a": 0.0,
    "cycle_life_beta": 1.3,
    "consider_temperature_effects": false,
    "capacity_temp_d0": 0.923,
    "capacity_temp_d1": 0.00345,
    "capacity_temp_d2": -3.75e-05,
    "capital_cost_per_string": 7000000.0,
    "replacement_cost_per_string": 5500000.0,
    "om_cost_per_string_per_year": 120000.0,
    "lifetime_years": 15
  },
  "converter": {
    "enabled": true,
    "use_search_space": true,
    "optimizer_kw_min": 0.0,
    "optimizer_kw_max": 6000.0,
    "optimizer_set_limits": false,
    "converter_model_name": "System Converter",
    "capacity_kw_options": [
      0.0,
      3000.0,
      6000.0
    ],
    "capital_cost_per_kw": 7000.0,
    "replacement_cost_per_kw": 5000.0,
    "om_cost_per_kw_per_year": 100.0,
    "inverter_lifetime_years": 15,
    "inverter_efficiency_pct": 95.0,
    "rectifier_relative_capacity_pct": 100.0,
    "rectifier_efficiency_pct": 95.0,
    "parallel_with_ac_generator": false
  },
  "grid": {
    "enabled": true,
    "grid_power_price_per_kwh": 8.0,
    "grid_sellback_price_per_kwh": 3.0,
    "sale_capacity_kw": 5000.0,
    "purchase_capacity_kw": 999999.0,
    "net_metering_enabled": false,
    "co2_emissions_g_per_kwh": 632.0
  }
}
```

Configuration snapshot: load_generation.json; SHA-256 FB34149C06D141BA1EDEE339AB699B3F958174BF821D99B955DFD20DCBD2C189

```json
{
  "method": "weekday_weekend_monthly",
  "weekday_monthly_profiles_kw": [
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ]
  ],
  "weekend_monthly_profiles_kw": [
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ]
  ],
  "daily_variability_pct": 0.0,
  "timestep_variability_pct": 0.0,
  "random_seed": 42,
  "preserve_annual_energy": true
}
```
- Input load.csv; SHA-256 F47B101431CAF9B5D11740D71793BF80C1A6B2128FCFADD9B7DBCF53602F30F9
- Input resources.csv; SHA-256 D9B279ECC5F52BA068EE946840A894EAF5C056ABA0207F809CD7287E35E4B80E
- optimization_candidate_summary.csv; 68041 bytes; SHA-256 A090789FBD680410CB39DC62DB8EDF163DB4190211D67059683322ABC9815D8C
- optimization_meta.json; 2958 bytes; SHA-256 A0396430505FD25C05F5EA0B46D42E1F4F0CD9895E064435DD91D282DDCAEA21
- results_economics.json; 1529 bytes; SHA-256 20EA3C8BE8BB37D59355A37D2F6D9E94BD9E232C707362A2D44A9ADF561BA8F5
- simulation_summary.json; 1853 bytes; SHA-256 AD9E53FAE79CB4561F90A22D9D31B7BB65E35B111104B2F5896CE26ABEBEA90F
- simulation_timesteps.csv; 1794423 bytes; SHA-256 A6E447DAF7374003BF444719C40987A55409DA0D5D2792A1B67E8AAB4EF03687

Saved output: simulation_summary.json

```json
{
    "total_load_kwh": 8760000.0,
    "total_served_load_kwh": 8760000.0,
    "total_unmet_load_kwh": 1.3358203432289883e-12,
    "total_excess_energy_kwh": 846.8737500669649,
    "total_pv_generation_kwh": 7250763.404144444,
    "total_wind_generation_kwh": 13168203.315972006,
    "total_grid_import_kwh": 451263.2737433609,
    "total_grid_export_kwh": 11746887.293590035,
    "total_battery_charge_kwh": 0.0,
    "total_battery_discharge_kwh": 0.0,
    "total_battery_discharge_dc_kwh": 0.0,
    "total_battery_throughput_kwh": 0.0,
    "total_inverter_loss_kwh": 362495.8265197191,
    "total_rectifier_loss_kwh": 0.0,
    "total_inverter_input_kwh": 7249916.530394376,
    "total_inverter_output_kwh": 6887420.703874631,
    "total_rectifier_input_kwh": 0.0,
    "total_rectifier_output_kwh": 0.0,
    "renewable_fraction": 0.9484859276548695,
    "annual_capacity_shortage_pct": 1.5249090676130003e-17,
    "unmet_load_fraction_pct": 1.5249090676130003e-17,
    "total_capacity_shortage_kwh": 1.3358203432289883e-12,
    "total_reserve_shortfall_kwh": 0.0,
    "max_reserve_shortfall_kw": 0.0,
    "reserve_shortfall_hours": 0,
    "gross_renewable_fraction": 1.0,
    "direct_renewable_to_load_kwh": 8308736.726256656,
    "renewable_from_battery_to_load_kwh": 0.0,
    "renewable_served_to_load_kwh": 8308736.726256656,
    "final_battery_soc_pct": 0.0,
    "min_battery_soc_pct": 0.0,
    "max_battery_soc_pct": 0.0,
    "final_soh_pct": 100.0,
    "min_effective_capacity_kwh": 0.0,
    "battery_throughput_basis": "internal_discharge_energy",
    "energy_balance": {
        "total_rows": 8760,
        "passed_rows": 8760,
        "failed_rows": 0,
        "max_abs_mismatch_kw": 9.094947017729282e-13,
        "mean_abs_mismatch_kw": 6.634327790329922e-14,
        "tolerance_kw": 1e-06
    }
}
```

Saved output: results_economics.json

```json
{
  "currency_symbol": "\u20b9",
  "project_life_years": 25.0,
  "real_discount_rate_pct": 3.773584905660377,
  "design": {
    "pv_capacity_kw": 5000.0,
    "wind_quantity": 4,
    "battery_quantity": 0,
    "converter_capacity_kw": 3000.0
  },
  "economics": {
    "direct_capital_cost": 726000000.0,
    "annual_fixed_om_cost": 15300000.0,
    "annual_grid_net_cost": -31630555.690823216,
    "replacement_cost_present_value": 180225045.43485025,
    "salvage_value_present_value": 108933685.33455096,
    "annualized_capital_cost": 45367191.2893869,
    "annualized_total_cost": 33491578.80923977,
    "net_present_cost": 535957495.37168825,
    "levelized_cost_of_energy": 1.6331868571642485,
    "pv_breakdown": {
      "capital": 225000000.0,
      "replacement_pv": 0.0,
      "om_pv": 48008261.876011625,
      "salvage_pv": 0.0
    },
    "wind_breakdown": {
      "capital": 480000000.0,
      "replacement_pv": 171619290.77567133,
      "om_pv": 192033047.5040465,
      "salvage_pv": 106953072.87392277
    },
    "battery_breakdown": {
      "capital": 0.0,
      "replacement_pv": 0.0,
      "om_pv": 0.0,
      "salvage_pv": 0.0
    },
    "converter_breakdown": {
      "capital": 21000000.0,
      "replacement_pv": 8605754.65917892,
      "om_pv": 4800826.187601163,
      "salvage_pv": 1980612.4606281994
    },
    "grid_breakdown": {
      "capital": 0.0,
      "replacement_pv": 0.0,
      "om_pv": -506176000.29627025,
      "salvage_pv": 0.0
    }
  }
}
```

Saved output: optimization_meta.json

```json
{
    "project_name": "bhuj_hybrid_test",
    "constraints_used": {
        "max_annual_capacity_shortage_pct": 0.0,
        "min_renewable_fraction_pct": 0.0,
        "reserve_load_pct": 10.0,
        "reserve_annual_peak_pct": 0.0,
        "reserve_solar_pct": 80.0,
        "reserve_wind_pct": 50.0,
        "enforce_operating_reserve": true
    },
    "economic_assumptions_used": {
        "project_life_years": 25.0,
        "real_discount_rate_pct": 3.773584905660377,
        "grid_purchase_price_per_kwh": 8.0,
        "grid_export_price_per_kwh": 3.0
    },
    "total_raw_combinations": 192,
    "total_valid_candidates": 132,
    "total_filtered_out": 60,
    "successful_runs": 132,
    "failed_runs": 0,
    "feasible_candidates": 132,
    "best_solution_summary": {
        "project_name": "bhuj_hybrid_test",
        "total_candidates": 132,
        "successful_runs": 132,
        "failed_runs": 0,
        "feasible_candidates": 132,
        "best_feasible": {
            "candidate_id": 53,
            "pv_capacity_kw": 5000.0,
            "wind_quantity": 4,
            "battery_quantity": 0,
            "converter_capacity_kw": 3000.0,
            "is_feasible": true,
            "failure_reasons": "",
            "annual_capacity_shortage_pct": 1.5249090676130003e-17,
            "renewable_fraction_pct": 94.84859276548696,
            "net_present_cost": 535957495.37168825,
            "levelized_cost_of_energy": 1.6331868571642485,
            "annualized_total_cost": 33491578.80923977,
            "energy_balance_passes": true
        },
        "lowest_npc": {
            "candidate_id": 53,
            "pv_capacity_kw": 5000.0,
            "wind_quantity": 4,
            "battery_quantity": 0,
            "converter_capacity_kw": 3000.0,
            "is_feasible": true,
            "failure_reasons": "",
            "annual_capacity_shortage_pct": 1.5249090676130003e-17,
            "renewable_fraction_pct": 94.84859276548696,
            "net_present_cost": 535957495.37168825,
            "levelized_cost_of_energy": 1.6331868571642485,
            "annualized_total_cost": 33491578.80923977,
            "energy_balance_passes": true
        },
        "lowest_lcoe": {
            "candidate_id": 86,
            "pv_capacity_kw": 10000.0,
            "wind_quantity": 4,
            "battery_quantity": 0,
            "converter_capacity_kw": 6000.0,
            "is_feasible": true,
            "failure_reasons": "",
            "annual_capacity_shortage_pct": 1.5249090676130003e-17,
            "renewable_fraction_pct": 95.17878810261432,
            "net_present_cost": 547866820.188513,
            "levelized_cost_of_energy": 1.2897843944244118,
            "annualized_total_cost": 34235783.51597852,
            "energy_balance_passes": true
        }
    },
    "battery_throughput_basis": "internal_discharge_energy"
}
```

### dhule

Configuration snapshot: project.json; SHA-256 A7AE54F889530F1365BA4366320AFB7007374CABDCD420DFBA116874C2C85583

```json
{
  "meta": {
    "name": "dhule",
    "author": "Shobhit Sharma",
    "description": "Dhule INR hybrid PV-wind-grid-converter-BESS validation case",
    "currency_symbol": "\u20b9",
    "currency_name": "INR"
  },
  "location": {
    "lat": 20.9042,
    "lon": 74.7749,
    "timezone": "Asia/Kolkata"
  },
  "economics": {
    "nominal_discount_rate_pct": 10.0,
    "inflation_rate_pct": 6.0,
    "project_lifetime_years": 25,
    "annual_capacity_shortage": 0.0
  },
  "load": {
    "scaled_annual_energy_kwh": null
  },
  "version": "1.0",
  "simulation_time_step_minutes": 60,
  "dispatch_strategy": "renewable_first"
}
```

Configuration snapshot: components.json; SHA-256 4DF0620C4950776B0E0AEB3053F6DE3D4D2F61824ED40114CC5FF81EDD71CC39

```json
{
  "pv": {
    "enabled": true,
    "use_search_space": true,
    "capacity_kw_options": [
      2000.0,
      3000.0,
      4000.0
    ],
    "optimizer_kw_min": 0.0,
    "optimizer_kw_max": 15000.0,
    "optimizer_set_limits": false,
    "capital_cost_per_kw": 45000.0,
    "replacement_cost_per_kw": 30000.0,
    "om_cost_per_kw_per_year": 600.0,
    "lifetime_years": 25,
    "derating_factor": 0.8,
    "bus": "DC",
    "mppt": {
      "enabled": false,
      "lifetime_years": 15,
      "sizing_mode": "ratio",
      "pv_to_conv_ratio_options": [
        1.0
      ],
      "capacity_kw_options": [
        1.0
      ],
      "efficiency_pct": 95.0,
      "use_efficiency_table": false
    },
    "orientation": {
      "enabled": true,
      "ground_reflectance_pct": 20.0,
      "tracking_system": "no_tracking",
      "use_default_slope": false,
      "panel_slope_deg": 21.0,
      "use_default_azimuth": false,
      "panel_azimuth_deg": 0.0,
      "use_clearness_index_cap": false,
      "kt_max": 0.82
    },
    "temperature": {
      "enabled": true,
      "temperature_coefficient_pct_per_degC": -0.5,
      "nominal_operating_cell_temp_c": 47.0,
      "efficiency_stc_pct": 13.0
    }
  },
  "wind": {
    "enabled": true,
    "use_search_space": true,
    "turbine_model_name": "Generic 1.5 MW",
    "rated_capacity_kw": 1500.0,
    "quantity_options": [
      1,
      2
    ],
    "optimizer_qty_min": 0,
    "optimizer_qty_max": 4,
    "optimizer_set_limits": false,
    "capital_cost_per_turbine": 120000000.0,
    "replacement_cost_per_turbine": 90000000.0,
    "om_cost_per_turbine_per_year": 3000000.0,
    "lifetime_years": 20,
    "hub_height_m": 80.0,
    "consider_temperature_effects": true,
    "bus": "AC",
    "power_curve": {
      "enabled": true,
      "wind_speed_points_mps": [
        0.0,
        4.0,
        4.0,
        5.0,
        6.0,
        7.0,
        8.0,
        9.0,
        10.0,
        11.0,
        12.0,
        13.0,
        14.0,
        16.0,
        20.0,
        25.0,
        25.0
      ],
      "power_output_points_kw": [
        0.0,
        0.0,
        80.0,
        150.0,
        250.0,
        400.0,
        600.0,
        850.0,
        1150.0,
        1350.0,
        1450.0,
        1490.0,
        1500.0,
        1500.0,
        1500.0,
        1500.0,
        0.0
      ]
    },
    "losses": {
      "enabled": true,
      "availability_losses_pct": 0.0,
      "turbine_performance_losses_pct": 0.0,
      "environmental_losses_pct": 0.0,
      "other_losses_pct": 0.0,
      "wake_effects_losses_pct": 0.0,
      "electrical_losses_pct": 0.0,
      "curtailment_losses_pct": 0.0
    },
    "maintenance": {
      "enabled": false
    }
  },
  "battery": {
    "enabled": true,
    "use_search_space": true,
    "optimizer_qty_min": 0,
    "optimizer_qty_max": 40,
    "optimizer_set_limits": false,
    "battery_model_name": "Generic 1 MWh Li-Ion BESS",
    "quantity_options": [
      2,
      4,
      6
    ],
    "nominal_voltage_v": 600.0,
    "nominal_capacity_kwh_per_string": 1000.0,
    "roundtrip_efficiency_pct": 90.0,
    "max_charge_current_a": 1670.0,
    "max_discharge_current_a": 5000.0,
    "string_size": 1,
    "initial_state_of_charge_pct": 50.0,
    "minimum_state_of_charge_pct": 20.0,
    "throughput_kwh": 3000000.0,
    "replacement_degradation_limit_pct": 0.0,
    "calendar_fade_pct_per_year": 0.0,
    "arrhenius_ea_ev": 0.0,
    "temperature_reference_c": 25.0,
    "cycle_life_a": 0.0,
    "cycle_life_beta": 1.3,
    "consider_temperature_effects": false,
    "capacity_temp_d0": 0.923,
    "capacity_temp_d1": 0.00345,
    "capacity_temp_d2": -3.75e-05,
    "capital_cost_per_string": 7000000.0,
    "replacement_cost_per_string": 5500000.0,
    "om_cost_per_string_per_year": 120000.0,
    "lifetime_years": 15
  },
  "converter": {
    "enabled": true,
    "use_search_space": true,
    "converter_model_name": "System Converter",
    "capacity_kw_options": [
      1500.0,
      2500.0,
      3500.0
    ],
    "optimizer_kw_min": 0.0,
    "optimizer_kw_max": 6000.0,
    "optimizer_set_limits": false,
    "capital_cost_per_kw": 7000.0,
    "replacement_cost_per_kw": 5000.0,
    "om_cost_per_kw_per_year": 100.0,
    "inverter_lifetime_years": 15,
    "inverter_efficiency_pct": 95.0,
    "rectifier_relative_capacity_pct": 100.0,
    "rectifier_efficiency_pct": 95.0,
    "parallel_with_ac_generator": false
  },
  "grid": {
    "enabled": true,
    "grid_power_price_per_kwh": 9.0,
    "grid_sellback_price_per_kwh": 2.0,
    "sale_capacity_kw": 999999.0,
    "purchase_capacity_kw": 999999.0,
    "net_metering_enabled": false,
    "co2_emissions_g_per_kwh": 632.0
  }
}
```

Configuration snapshot: load_generation.json; SHA-256 FB34149C06D141BA1EDEE339AB699B3F958174BF821D99B955DFD20DCBD2C189

```json
{
  "method": "weekday_weekend_monthly",
  "weekday_monthly_profiles_kw": [
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ]
  ],
  "weekend_monthly_profiles_kw": [
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ]
  ],
  "daily_variability_pct": 0.0,
  "timestep_variability_pct": 0.0,
  "random_seed": 42,
  "preserve_annual_energy": true
}
```
- Input load.csv; SHA-256 F47B101431CAF9B5D11740D71793BF80C1A6B2128FCFADD9B7DBCF53602F30F9
- Input resources.csv; SHA-256 28C21CAECFE7D3EFF6039D63E2F765A9CF5519ABD0DDB88230D8C7872605A2A1
- insolare_optimizer_meta.json; 1224 bytes; SHA-256 33AC124E57ACE2B549CCC182AA5C8F17C273E1BF1CD2E77E9DBDCA0FC64541DF
- insolare_optimizer_summary.csv; 1523 bytes; SHA-256 4E65395EFFA38D552DF291E2C9D9C532B2EA3A30E70BBE47C9D035C27CDF14EA
- optimization_candidate_summary.csv; 30472 bytes; SHA-256 1D3FDAD5AF0C2C06D4ED8C6ED496BA78800ED645AA640E6FBB5E3B8995E743D6
- optimization_meta.json; 2923 bytes; SHA-256 000DE8F1FD17AA9805F3B7FCAE64510C6EA231F8BA1E3786127CFEF14BAFBA05
- results_economics.json; 1569 bytes; SHA-256 F93C068B2AE0C5556AE4C1081645610CB448594097C1780541A7B126956DFF92
- simulation_hourly.csv; 2105211 bytes; SHA-256 83B4F156713C14573C7C8FEFFC0A2C4A76BC0CD6081DBC63AA108AE12D7D6B33
- simulation_summary.json; 1998 bytes; SHA-256 EF5578E74E11A940F9ED9734EB84534FECF2F60EDD1FB9E02DA7755300943E42
- simulation_timesteps.csv; 2496203 bytes; SHA-256 213D8850D28F68B079910A33CEB3DCCF06F83AD5A4DBF85FA2323EA19A2863C2

Saved output: simulation_summary.json

```json
{
    "total_load_kwh": 8760000.0,
    "total_served_load_kwh": 8760000.0,
    "total_unmet_load_kwh": 2.345901251032956e-13,
    "total_excess_energy_kwh": 211049.90074192113,
    "total_pv_generation_kwh": 5716990.5203417195,
    "total_wind_generation_kwh": 2077676.5902154474,
    "total_grid_import_kwh": 2142104.8484928957,
    "total_grid_export_kwh": 518633.71953902434,
    "total_battery_charge_kwh": 1825625.160667136,
    "total_battery_discharge_kwh": 1562552.5948446738,
    "total_battery_discharge_dc_kwh": 1644792.2050996376,
    "total_battery_throughput_kwh": 1733763.2152685802,
    "total_inverter_loss_kwh": 266255.3832016135,
    "total_rectifier_loss_kwh": 0.0,
    "total_inverter_input_kwh": 5325107.664032315,
    "total_inverter_output_kwh": 5058852.280830629,
    "total_rectifier_input_kwh": 0.0,
    "total_rectifier_output_kwh": 0.0,
    "renewable_fraction": 0.7552799165562735,
    "annual_capacity_shortage_pct": 2.677969464649493e-18,
    "unmet_load_fraction_pct": 2.677969464649493e-18,
    "total_capacity_shortage_kwh": 2.345901251032956e-13,
    "total_reserve_shortfall_kwh": 0.0,
    "max_reserve_shortfall_kw": 0.0,
    "reserve_shortfall_hours": 0,
    "gross_renewable_fraction": 0.8898021815704529,
    "direct_renewable_to_load_kwh": 5055342.556662546,
    "renewable_from_battery_to_load_kwh": 1560909.5123704106,
    "renewable_served_to_load_kwh": 6616252.069032956,
    "final_battery_soc_pct": 20.00000000000001,
    "min_battery_soc_pct": 19.999999999999996,
    "max_battery_soc_pct": 100.0,
    "final_soh_pct": 98.07359642747936,
    "min_effective_capacity_kwh": 5884.415785648762,
    "battery_throughput_basis": "internal_discharge_energy",
    "energy_balance": {
        "total_rows": 8760,
        "passed_rows": 8760,
        "failed_rows": 0,
        "max_abs_mismatch_kw": 4.547473508864641e-13,
        "mean_abs_mismatch_kw": 5.228815858223641e-14,
        "tolerance_kw": 1e-06
    }
}
```

Saved output: results_economics.json

```json
{
  "currency_symbol": "\u20b9",
  "project_life_years": 25.0,
  "real_discount_rate_pct": 3.773584905660377,
  "design": {
    "pv_capacity_kw": 4000.0,
    "wind_quantity": 1,
    "battery_quantity": 6,
    "converter_capacity_kw": 1500.0
  },
  "economics": {
    "direct_capital_cost": 352500000.0,
    "annual_fixed_om_cost": 6270000.0,
    "annual_grid_net_cost": 18241676.197358012,
    "replacement_cost_present_value": 84965125.02792788,
    "salvage_value_present_value": 35467165.07978533,
    "annualized_capital_cost": 22027458.580590747,
    "annualized_total_cost": 49632224.8845628,
    "net_present_cost": 794252283.249064,
    "levelized_cost_of_energy": 5.349087633456944,
    "pv_breakdown": {
      "capital": 180000000.0,
      "replacement_pv": 0.0,
      "om_pv": 38406609.500809304,
      "salvage_pv": 0.0
    },
    "wind_breakdown": {
      "capital": 120000000.0,
      "replacement_pv": 42904822.69391783,
      "om_pv": 48008261.876011625,
      "salvage_pv": 26738268.21848069
    },
    "battery_breakdown": {
      "capital": 42000000.0,
      "replacement_pv": 37757425.00442059,
      "om_pv": 11521982.85024279,
      "salvage_pv": 7738590.630990541
    },
    "converter_breakdown": {
      "capital": 10500000.0,
      "replacement_pv": 4302877.32958946,
      "om_pv": 2400413.0938005815,
      "salvage_pv": 990306.2303140997
    },
    "grid_breakdown": {
      "capital": 0.0,
      "replacement_pv": 0.0,
      "om_pv": 291917055.9800571,
      "salvage_pv": 0.0
    }
  }
}
```

Saved output: optimization_meta.json

```json
{
    "project_name": "dhule",
    "constraints_used": {
        "max_annual_capacity_shortage_pct": 0.0,
        "min_renewable_fraction_pct": 0.0,
        "reserve_load_pct": 10.0,
        "reserve_annual_peak_pct": 0.0,
        "reserve_solar_pct": 80.0,
        "reserve_wind_pct": 50.0,
        "enforce_operating_reserve": true
    },
    "economic_assumptions_used": {
        "project_life_years": 25.0,
        "real_discount_rate_pct": 3.773584905660377,
        "grid_purchase_price_per_kwh": 9.0,
        "grid_export_price_per_kwh": 2.0
    },
    "total_raw_combinations": 54,
    "total_valid_candidates": 54,
    "total_filtered_out": 0,
    "successful_runs": 54,
    "failed_runs": 0,
    "feasible_candidates": 54,
    "best_solution_summary": {
        "project_name": "dhule",
        "total_candidates": 54,
        "successful_runs": 54,
        "failed_runs": 0,
        "feasible_candidates": 54,
        "best_feasible": {
            "candidate_id": 43,
            "pv_capacity_kw": 4000.0,
            "wind_quantity": 1,
            "battery_quantity": 6,
            "converter_capacity_kw": 1500.0,
            "is_feasible": true,
            "failure_reasons": "",
            "annual_capacity_shortage_pct": 2.677969464649493e-18,
            "renewable_fraction_pct": 75.68862429443607,
            "net_present_cost": 793047880.6161633,
            "levelized_cost_of_energy": 5.3473483502097645,
            "annualized_total_cost": 49556962.67432003,
            "energy_balance_passes": true
        },
        "lowest_npc": {
            "candidate_id": 43,
            "pv_capacity_kw": 4000.0,
            "wind_quantity": 1,
            "battery_quantity": 6,
            "converter_capacity_kw": 1500.0,
            "is_feasible": true,
            "failure_reasons": "",
            "annual_capacity_shortage_pct": 2.677969464649493e-18,
            "renewable_fraction_pct": 75.68862429443607,
            "net_present_cost": 793047880.6161633,
            "levelized_cost_of_energy": 5.3473483502097645,
            "annualized_total_cost": 49556962.67432003,
            "energy_balance_passes": true
        },
        "lowest_lcoe": {
            "candidate_id": 47,
            "pv_capacity_kw": 4000.0,
            "wind_quantity": 2,
            "battery_quantity": 2,
            "converter_capacity_kw": 2500.0,
            "is_feasible": true,
            "failure_reasons": "",
            "annual_capacity_shortage_pct": 6.245638202457501e-18,
            "renewable_fraction_pct": 78.29747681686932,
            "net_present_cost": 829214425.3150463,
            "levelized_cost_of_energy": 4.5333605454903045,
            "annualized_total_cost": 51816982.71788806,
            "energy_balance_passes": true
        }
    },
    "battery_throughput_basis": "internal_discharge_energy"
}
```

### dhule_15min

Configuration snapshot: project.json; SHA-256 FA40C055D9C8BA89FA22A71232787EDF85733E8ADCC6A720D44EBC40797F80DC

```json
{
  "meta": {
    "name": "dhule_15min",
    "author": "nm",
    "description": "Dhule INR hybrid PV-wind-grid-converter-BESS validation case",
    "currency_symbol": "₹",
    "currency_name": "INR"
  },
  "location": {
    "lat": 20.9042,
    "lon": 74.7749,
    "timezone": "Asia/Kolkata"
  },
  "economics": {
    "nominal_discount_rate_pct": 10.0,
    "inflation_rate_pct": 6.0,
    "project_lifetime_years": 25,
    "annual_capacity_shortage": 0.0
  },
  "load": {
    "scaled_annual_energy_kwh": null
  },
  "version": "1.0",
  "simulation_time_step_minutes": 15,
  "dispatch_strategy": "renewable_first"
}
```

Configuration snapshot: components.json; SHA-256 976978EC411F554C54269BDFF0BBF99B76C4B443D1BF7D184D99C448806B63C9

```json
{
  "pv": {
    "enabled": true,
    "use_search_space": true,
    "capacity_kw_options": [
      2000.0,
      3000.0,
      4000.0
    ],
    "capital_cost_per_kw": 45000.0,
    "replacement_cost_per_kw": 30000.0,
    "om_cost_per_kw_per_year": 600.0,
    "lifetime_years": 25,
    "derating_factor": 0.8,
    "bus": "DC",
    "mppt": {
      "enabled": false,
      "lifetime_years": 15,
      "sizing_mode": "ratio",
      "pv_to_conv_ratio_options": [
        1.0
      ],
      "capacity_kw_options": [
        1.0
      ],
      "efficiency_pct": 95.0,
      "use_efficiency_table": false
    },
    "orientation": {
      "enabled": true,
      "ground_reflectance_pct": 20.0,
      "tracking_system": "no_tracking",
      "use_default_slope": false,
      "panel_slope_deg": 21.0,
      "use_default_azimuth": false,
      "panel_azimuth_deg": 0.0,
      "use_clearness_index_cap": false,
      "kt_max": 0.82
    },
    "temperature": {
      "enabled": true,
      "temperature_coefficient_pct_per_degC": -0.5,
      "nominal_operating_cell_temp_c": 47.0,
      "efficiency_stc_pct": 13.0
    }
  },
  "wind": {
    "enabled": true,
    "use_search_space": true,
    "turbine_model_name": "Generic 1.5 MW",
    "rated_capacity_kw": 1500.0,
    "quantity_options": [
      1,
      2
    ],
    "capital_cost_per_turbine": 120000000.0,
    "replacement_cost_per_turbine": 90000000.0,
    "om_cost_per_turbine_per_year": 3000000.0,
    "lifetime_years": 20,
    "hub_height_m": 80.0,
    "consider_temperature_effects": false,
    "bus": "AC",
    "power_curve": {
      "enabled": true,
      "wind_speed_points_mps": [
        0.0,
        4.0,
        4.0,
        5.0,
        6.0,
        7.0,
        8.0,
        9.0,
        10.0,
        11.0,
        12.0,
        13.0,
        14.0,
        16.0,
        20.0,
        25.0,
        25.0
      ],
      "power_output_points_kw": [
        0.0,
        0.0,
        80.0,
        150.0,
        250.0,
        400.0,
        600.0,
        850.0,
        1150.0,
        1350.0,
        1450.0,
        1490.0,
        1500.0,
        1500.0,
        1500.0,
        1500.0,
        0.0
      ]
    },
    "losses": {
      "enabled": true,
      "availability_losses_pct": 0.0,
      "turbine_performance_losses_pct": 0.0,
      "environmental_losses_pct": 0.0,
      "other_losses_pct": 0.0,
      "wake_effects_losses_pct": 0.0,
      "electrical_losses_pct": 0.0,
      "curtailment_losses_pct": 0.0
    },
    "maintenance": {
      "enabled": false
    }
  },
  "battery": {
    "enabled": true,
    "use_search_space": true,
    "battery_model_name": "Generic 1 MWh Li-Ion BESS",
    "quantity_options": [
      2,
      4,
      6
    ],
    "nominal_voltage_v": 600.0,
    "nominal_capacity_kwh_per_string": 1000.0,
    "roundtrip_efficiency_pct": 90.0,
    "max_charge_current_a": 1670.0,
    "max_discharge_current_a": 5000.0,
    "string_size": 1,
    "initial_state_of_charge_pct": 50.0,
    "minimum_state_of_charge_pct": 20.0,
    "throughput_kwh": 3000000.0,
    "replacement_degradation_limit_pct": 20.0,
    "calendar_fade_pct_per_year": 0.0,
    "arrhenius_ea_ev": 0.0,
    "temperature_reference_c": 25.0,
    "cycle_life_a": 0.0,
    "cycle_life_beta": 1.3,
    "consider_temperature_effects": false,
    "capacity_temp_d0": 0.923,
    "capacity_temp_d1": 0.00345,
    "capacity_temp_d2": -3.75e-05,
    "capital_cost_per_string": 7000000.0,
    "replacement_cost_per_string": 5500000.0,
    "om_cost_per_string_per_year": 120000.0,
    "lifetime_years": 15
  },
  "converter": {
    "enabled": true,
    "use_search_space": true,
    "converter_model_name": "System Converter",
    "capacity_kw_options": [
      1500.0,
      2500.0,
      3500.0
    ],
    "capital_cost_per_kw": 7000.0,
    "replacement_cost_per_kw": 5000.0,
    "om_cost_per_kw_per_year": 100.0,
    "inverter_lifetime_years": 15,
    "inverter_efficiency_pct": 95.0,
    "rectifier_relative_capacity_pct": 100.0,
    "rectifier_efficiency_pct": 95.0,
    "parallel_with_ac_generator": false
  },
  "grid": {
    "enabled": true,
    "grid_power_price_per_kwh": 9.0,
    "grid_sellback_price_per_kwh": 2.0,
    "sale_capacity_kw": 999999.0,
    "purchase_capacity_kw": 999999.0,
    "net_metering_enabled": false,
    "co2_emissions_g_per_kwh": 632.0
  }
}
```

Configuration snapshot: load_generation.json; SHA-256 FB34149C06D141BA1EDEE339AB699B3F958174BF821D99B955DFD20DCBD2C189

```json
{
  "method": "weekday_weekend_monthly",
  "weekday_monthly_profiles_kw": [
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ]
  ],
  "weekend_monthly_profiles_kw": [
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ]
  ],
  "daily_variability_pct": 0.0,
  "timestep_variability_pct": 0.0,
  "random_seed": 42,
  "preserve_annual_energy": true
}
```
- Input load.csv; SHA-256 DA6B7AF3F9F130902EE2109509A12E5E547FE4B203EDC1DAD9FCE36A02F7502E
- Input resources.csv; SHA-256 955D527CEF6794D627BE6AEF83CEC2D67DE6E802ABCB434CDEC18DE78864268E
- insolare_optimizer_meta.json; 1224 bytes; SHA-256 33AC124E57ACE2B549CCC182AA5C8F17C273E1BF1CD2E77E9DBDCA0FC64541DF
- insolare_optimizer_summary.csv; 1523 bytes; SHA-256 4E65395EFFA38D552DF291E2C9D9C532B2EA3A30E70BBE47C9D035C27CDF14EA
- optimization_candidate_summary.csv; 30448 bytes; SHA-256 8ED7381E77CB964851D8A2848621897D80409D5A88AC83601809D43B77BCD484
- optimization_meta.json; 3493 bytes; SHA-256 B3410B78E85A268B9E9A61CA343580DBEFF35CE6E7C270B57BCEA21D799FBBF1
- results_economics.json; 1573 bytes; SHA-256 4B2A58633BD03CDA9883ED45C58FAC642096D6BC1B3436770468F7FA909D2961
- simulation_hourly.csv; 1870914 bytes; SHA-256 4ECD0357C010FAFBAD232D1E1F656E2BD399940B1198FF7F9C80BAA47E32B568
- simulation_summary.json; 1966 bytes; SHA-256 728532ED2E6229CBACBF2651CE977201F652CA645C8AE1DC107AA16056D717D9
- simulation_timesteps.csv; 8114343 bytes; SHA-256 1EC603634AC701D62C7ABE6EBEBE87310D3C45258E7C8921493B6E77EE080615

Saved output: simulation_summary.json

```json
{
    "total_load_kwh": 12574250.0,
    "total_served_load_kwh": 12574250.0,
    "total_unmet_load_kwh": 4.09505762632989e-12,
    "total_excess_energy_kwh": 0.0,
    "total_pv_generation_kwh": 5624374.328837303,
    "total_wind_generation_kwh": 4319084.1013149,
    "total_grid_import_kwh": 3418267.6413151473,
    "total_grid_export_kwh": 350383.37374886696,
    "total_battery_charge_kwh": 1532238.1179638684,
    "total_battery_discharge_kwh": 1311719.8562176772,
    "total_battery_discharge_dc_kwh": 1380757.7433870223,
    "total_battery_throughput_kwh": 1456497.9306754463,
    "total_inverter_loss_kwh": 279475.079331998,
    "total_rectifier_loss_kwh": 6137.243809457314,
    "total_inverter_input_kwh": 5589501.586640391,
    "total_inverter_output_kwh": 5310026.507308058,
    "total_rectifier_input_kwh": 122744.87618914558,
    "total_rectifier_output_kwh": 116607.63237968789,
    "renewable_fraction": 0.7280216389308647,
    "annual_capacity_shortage_pct": 3.2567012953694177e-17,
    "unmet_load_fraction_pct": 3.2567012953694177e-17,
    "total_capacity_shortage_kwh": 4.09505762632989e-12,
    "total_reserve_shortfall_kwh": 0.0,
    "max_reserve_shortfall_kw": 0.0,
    "reserve_shortfall_hours": 0,
    "gross_renewable_fraction": 0.7907794445117764,
    "direct_renewable_to_load_kwh": 7844262.502467321,
    "renewable_from_battery_to_load_kwh": 1310063.5908591042,
    "renewable_served_to_load_kwh": 9154326.093326425,
    "final_battery_soc_pct": 20.000000000000018,
    "min_battery_soc_pct": 19.999999999999996,
    "max_battery_soc_pct": 100.0,
    "final_soh_pct": 96.76333793183234,
    "min_effective_capacity_kwh": 5805.80027590994,
    "energy_balance": {
        "total_rows": 35040,
        "passed_rows": 35040,
        "failed_rows": 0,
        "max_abs_mismatch_kw": 9.094947017729282e-13,
        "mean_abs_mismatch_kw": 4.3323639957098714e-14,
        "tolerance_kw": 1e-06
    }
}
```

Saved output: results_economics.json

```json
{
  "currency_symbol": "\u20b9",
  "project_life_years": 25.0,
  "real_discount_rate_pct": 3.773584905660377,
  "design": {
    "pv_capacity_kw": 4000.0,
    "wind_quantity": 2,
    "battery_quantity": 6,
    "converter_capacity_kw": 1500.0
  },
  "economics": {
    "direct_capital_cost": 472500000.0,
    "annual_fixed_om_cost": 9270000.0,
    "annual_grid_net_cost": 29655652.309028137,
    "replacement_cost_present_value": 123993061.17032835,
    "salvage_value_present_value": 67492048.45871244,
    "annualized_capital_cost": 29526167.88462164,
    "annualized_total_cost": 71982525.77454777,
    "net_present_cost": 1151918649.2937489,
    "levelized_cost_of_energy": 5.597237088191173,
    "pv_breakdown": {
      "capital": 180000000.0,
      "replacement_pv": 0.0,
      "om_pv": 38406609.500809304,
      "salvage_pv": 0.0
    },
    "wind_breakdown": {
      "capital": 240000000.0,
      "replacement_pv": 85809645.38783567,
      "om_pv": 96016523.75202325,
      "salvage_pv": 53476536.43696138
    },
    "battery_breakdown": {
      "capital": 42000000.0,
      "replacement_pv": 33880538.45290323,
      "om_pv": 11521982.85024279,
      "salvage_pv": 13025205.791436957
    },
    "converter_breakdown": {
      "capital": 10500000.0,
      "replacement_pv": 4302877.32958946,
      "om_pv": 2400413.0938005815,
      "salvage_pv": 990306.2303140997
    },
    "grid_breakdown": {
      "capital": 0.0,
      "replacement_pv": 0.0,
      "om_pv": 474572107.38525724,
      "salvage_pv": 0.0
    }
  }
}
```

Saved output: optimization_meta.json

```json
{
    "project_name": "dhule_15min",
    "constraints_used": {
        "max_annual_capacity_shortage_pct": 0.0,
        "min_renewable_fraction_pct": 0.0,
        "reserve_load_pct": 10.0,
        "reserve_annual_peak_pct": 0.0,
        "reserve_solar_pct": 80.0,
        "reserve_wind_pct": 50.0,
        "enforce_operating_reserve": true
    },
    "economic_assumptions_used": {
        "project_life_years": 25.0,
        "real_discount_rate_pct": 3.773584905660377,
        "grid_purchase_price_per_kwh": 9.0,
        "grid_export_price_per_kwh": 2.0
    },
    "total_raw_combinations": 54,
    "total_valid_candidates": 54,
    "total_filtered_out": 0,
    "successful_runs": 54,
    "failed_runs": 0,
    "feasible_candidates": 54,
    "best_solution_summary": {
        "project_name": "dhule_15min",
        "total_candidates": 54,
        "successful_runs": 54,
        "failed_runs": 0,
        "feasible_candidates": 54,
        "best_feasible": {
            "candidate_id": 52,
            "pv_capacity_kw": 4000.0,
            "wind_quantity": 2,
            "battery_quantity": 6,
            "converter_capacity_kw": 1500.0,
            "is_feasible": true,
            "failure_reasons": "",
            "annual_capacity_shortage_pct": 1.4823575450171386e-17,
            "renewable_fraction_pct": 72.79083156663246,
            "net_present_cost": 1161897457.185904,
            "levelized_cost_of_energy": 5.651092262955609,
            "annualized_total_cost": 72606093.93774812,
            "energy_balance_passes": true
        },
        "lowest_npc": {
            "candidate_id": 52,
            "pv_capacity_kw": 4000.0,
            "wind_quantity": 2,
            "battery_quantity": 6,
            "converter_capacity_kw": 1500.0,
            "is_feasible": true,
            "failure_reasons": "",
            "annual_capacity_shortage_pct": 1.4823575450171386e-17,
            "renewable_fraction_pct": 72.79083156663246,
            "net_present_cost": 1161897457.185904,
            "levelized_cost_of_energy": 5.651092262955609,
            "annualized_total_cost": 72606093.93774812,
            "energy_balance_passes": true
        },
        "lowest_lcoe": {
            "candidate_id": 47,
            "pv_capacity_kw": 4000.0,
            "wind_quantity": 2,
            "battery_quantity": 2,
            "converter_capacity_kw": 2500.0,
            "is_feasible": true,
            "failure_reasons": "",
            "annual_capacity_shortage_pct": 1.3467389144169642e-17,
            "renewable_fraction_pct": 66.75656457056263,
            "net_present_cost": 1206192916.2234437,
            "levelized_cost_of_energy": 5.472498569981054,
            "annualized_total_cost": 75374083.69450743,
            "energy_balance_passes": true
        },
        "technical_best": {
            "candidate_id": 1,
            "pv_capacity_kw": 2000.0,
            "wind_quantity": 1,
            "battery_quantity": 2,
            "converter_capacity_kw": 1500.0,
            "is_feasible": true,
            "failure_reasons": "",
            "annual_capacity_shortage_pct": 0.0,
            "renewable_fraction_pct": 38.415374323936106,
            "net_present_cost": 1447512123.6032324,
            "levelized_cost_of_energy": 7.193585189945772,
            "annualized_total_cost": 90453938.57467562,
            "energy_balance_passes": true
        }
    }
}
```

### karnataka_wind_generation

Configuration snapshot: project.json; SHA-256 EC5B9467E0F15F28E668C079169EA0736144A5A1E3E533E1AA881BCB9167FBDE

```json
{
  "meta": {
    "name": "karnataka_wind_generation",
    "author": "Shobhit",
    "description": "Calculate the Wind Generation.",
    "currency_symbol": "\u20b9",
    "currency_name": "INR"
  },
  "location": {
    "lat": 14.59,
    "lon": 76.67,
    "timezone": "Asia/Kolkata"
  },
  "economics": {
    "nominal_discount_rate_pct": 10.0,
    "inflation_rate_pct": 6.0,
    "project_lifetime_years": 25,
    "annual_capacity_shortage": 0.0
  },
  "load": {
    "scaled_annual_energy_kwh": null
  },
  "version": "1.0",
  "simulation_time_step_minutes": 60,
  "dispatch_strategy": "renewable_first"
}
```

Configuration snapshot: components.json; SHA-256 537F2BFB4ADE076F80125916BB84747440567DE1C3F1C7E9AF39BA0CA9CB58D4

```json
{
  "pv": {
    "enabled": false,
    "use_search_space": true,
    "capacity_kw_options": [
      0.0,
      1000.0
    ],
    "optimizer_kw_min": 0.0,
    "optimizer_kw_max": 15000.0,
    "optimizer_set_limits": false,
    "capital_cost_per_kw": 2500.0,
    "replacement_cost_per_kw": 2500.0,
    "om_cost_per_kw_per_year": 10.0,
    "lifetime_years": 25,
    "derating_factor": 0.8,
    "bus": "DC",
    "mppt": {
      "enabled": false,
      "lifetime_years": 15,
      "sizing_mode": "ratio",
      "pv_to_conv_ratio_options": [
        1.0
      ],
      "capacity_kw_options": [
        1.0
      ],
      "efficiency_pct": 95.0,
      "use_efficiency_table": false
    },
    "orientation": {
      "enabled": true,
      "ground_reflectance_pct": 20.0,
      "tracking_system": "no_tracking",
      "use_default_slope": true,
      "panel_slope_deg": null,
      "use_default_azimuth": true,
      "panel_azimuth_deg": null,
      "use_clearness_index_cap": false,
      "kt_max": 0.82
    },
    "temperature": {
      "enabled": true,
      "temperature_coefficient_pct_per_degC": -0.5,
      "nominal_operating_cell_temp_c": 47.0,
      "efficiency_stc_pct": 13.0
    }
  },
  "wind": {
    "enabled": true,
    "use_search_space": true,
    "optimizer_qty_min": 0,
    "optimizer_qty_max": 4,
    "optimizer_set_limits": false,
    "turbine_model_name": "Gamesa G132-3.3MW",
    "rated_capacity_kw": 3300.0,
    "quantity_options": [
      1
    ],
    "capital_cost_per_turbine": 200000000.0,
    "replacement_cost_per_turbine": 150000000.0,
    "om_cost_per_turbine_per_year": 3000000.0,
    "lifetime_years": 20,
    "hub_height_m": 100.0,
    "consider_temperature_effects": true,
    "bus": "AC",
    "power_curve": {
      "enabled": true,
      "wind_speed_points_mps": [
        0.0,
        2.0,
        3.0,
        4.0,
        5.0,
        6.0,
        7.0,
        8.0,
        9.0,
        10.0,
        11.0,
        12.0,
        13.0,
        14.0,
        15.0,
        16.0,
        17.0,
        18.0,
        19.0,
        20.0,
        21.0,
        22.0,
        23.0,
        24.0,
        25.0,
        25.001
      ],
      "power_output_points_kw": [
        0.0,
        0.0,
        36.0,
        168.0,
        433.0,
        815.0,
        1326.0,
        1991.0,
        2678.0,
        3103.0,
        3254.0,
        3290.0,
        3300.0,
        3299.0,
        3299.0,
        3299.0,
        3288.0,
        3288.0,
        3254.0,
        3179.0,
        3049.0,
        2876.0,
        2691.0,
        2520.0,
        2381.0,
        0.0
      ]
    },
    "losses": {
      "enabled": true,
      "availability_losses_pct": 0.0,
      "turbine_performance_losses_pct": 0.0,
      "environmental_losses_pct": 0.0,
      "other_losses_pct": 0.0,
      "wake_effects_losses_pct": 0.0,
      "electrical_losses_pct": 0.0,
      "curtailment_losses_pct": 0.0
    },
    "maintenance": {
      "enabled": false
    }
  },
  "battery": {
    "enabled": false,
    "use_search_space": true,
    "battery_model_name": "Generic 1MWh Li-Ion",
    "quantity_options": [
      0,
      5,
      10
    ],
    "optimizer_qty_min": 0,
    "optimizer_qty_max": 40,
    "optimizer_set_limits": false,
    "nominal_voltage_v": 600.0,
    "nominal_capacity_kwh_per_string": 1000.0,
    "roundtrip_efficiency_pct": 90.0,
    "max_charge_current_a": 1670.0,
    "max_discharge_current_a": 5000.0,
    "string_size": 1,
    "initial_state_of_charge_pct": 100.0,
    "minimum_state_of_charge_pct": 20.0,
    "throughput_kwh": 3000000.0,
    "replacement_degradation_limit_pct": 20.0,
    "calendar_fade_pct_per_year": 0.0,
    "arrhenius_ea_ev": 0.0,
    "temperature_reference_c": 25.0,
    "cycle_life_a": 0.0,
    "cycle_life_beta": 1.3,
    "consider_temperature_effects": false,
    "capacity_temp_d0": 0.923,
    "capacity_temp_d1": 0.00345,
    "capacity_temp_d2": -3.75e-05,
    "capital_cost_per_string": 700000.0,
    "replacement_cost_per_string": 700000.0,
    "om_cost_per_string_per_year": 10000.0,
    "lifetime_years": 15
  },
  "converter": {
    "enabled": false,
    "use_search_space": true,
    "converter_model_name": "System Converter",
    "capacity_kw_options": [
      0.0,
      1000.0
    ],
    "optimizer_kw_min": 0.0,
    "optimizer_kw_max": 6000.0,
    "optimizer_set_limits": false,
    "capital_cost_per_kw": 300.0,
    "replacement_cost_per_kw": 300.0,
    "om_cost_per_kw_per_year": 0.0,
    "inverter_lifetime_years": 15,
    "inverter_efficiency_pct": 95.0,
    "rectifier_relative_capacity_pct": 100.0,
    "rectifier_efficiency_pct": 95.0,
    "parallel_with_ac_generator": false
  },
  "grid": {
    "enabled": true,
    "grid_power_price_per_kwh": 6.0,
    "grid_sellback_price_per_kwh": 3.0,
    "sale_capacity_kw": 999999.0,
    "purchase_capacity_kw": 999999.0,
    "net_metering_enabled": false,
    "co2_emissions_g_per_kwh": 632.0
  }
}
```

Configuration snapshot: load_generation.json; SHA-256 48E2338DA436C55D6C2A4F3A521CAE96758CC729D42BE34DA7EBDB18B44A8A19

```json
{
  "method": "weekday_weekend_monthly",
  "weekday_monthly_profiles_kw": [
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ]
  ],
  "weekend_monthly_profiles_kw": [
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ],
    [
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0,
      1000.0
    ]
  ],
  "daily_variability_pct": 10.0,
  "timestep_variability_pct": 20.0,
  "random_seed": 42,
  "preserve_annual_energy": true
}
```
- Input load.csv; SHA-256 DE77C8933230B928CD58D4E66A520560F833FFF3EA38966837B7E47601F2C781
- Input resources.csv; SHA-256 32DD892F261B2DFE478A393D74AC2A72BE4A386F5CEAF35D28BAAF5849E2F98B
- _ctrl.srw; 184082 bytes; SHA-256 78F172DA44A1F4BF444FE3B8AF646629DDBF93AF677640765655E7B20ECC8595
- _ty.srw; 185072 bytes; SHA-256 94B2ADC6F246DD18BB5D27F260BA9869D9FD6F17400AB64207E91467DC9E7137
- optimization_candidate_summary.csv; 1485 bytes; SHA-256 1474BC0ADF44B04758DEFFA8C898D310AA17FB9F3BF914E92C4EB49EFC0DC2B7
- optimization_meta.json; 3435 bytes; SHA-256 F6E8CAB6FF58199FF4D041A0A1197F58FDD97EA9BB421D7796D9A4A5F79946CB
- pv_scada_comparison_2026-07-15.csv; 15706 bytes; SHA-256 DBB9C9AE2C7AD42D70464A44E0207AA25D3CB796D2FA48B900C69C2D047A373D
- pv_scada_comparison_2026-07-15_summary.json; 1949 bytes; SHA-256 BC6E6846DFAC106E1253C7D00F11EF8352B7C3AE9AADA1CC340CC35163D66DEF
- pv_scada_comparison_2026-07-16.csv; 15575 bytes; SHA-256 99CC41FB6B4B333B785B897D9ED12DFBC57B3B0677918697F101FCB450AE6060
- pv_scada_comparison_2026-07-16_summary.json; 1950 bytes; SHA-256 6823AADAB0B301AF9F92470A0DE98D14EB0BE64B52A691D6F7DB33681B6BAF52
- pv_scada_comparison_2026-07-17.csv; 15822 bytes; SHA-256 F591A01899FD9B0E2EB249E21C179450135F6F61CA75C4CA7719D01A44AE2569
- pv_scada_comparison_2026-07-17_summary.json; 1972 bytes; SHA-256 694A537189DC9BDF1A4A8D838181A599ED33135F22D33CA8D562F9C765239041
- pv_scada_comparison_2026-07-18.csv; 15792 bytes; SHA-256 B94B9AFE3D18B15A0BCBA51FF85709A7FFA9FFFE548543D755B312249B6066DA
- pv_scada_comparison_2026-07-18_summary.json; 1969 bytes; SHA-256 AF94CE01DE7A3B1175939906DE090A2EB244F0D34F13BB65ED594C077B90CB3F
- results_economics.json; 1443 bytes; SHA-256 546963C88B5DBCF1ADB41204EB94CC87FDD0CC40750ED6211966BA6D56325F64
- simulation_hourly - Copy.csv; 785622 bytes; SHA-256 BD4F7BFA0EC33D61531EDA14B63BBE7CACA3310DC2A7EA91DC82D467298FC118
- simulation_hourly.csv; 1600807 bytes; SHA-256 02CFCE64A5DD5BF5EBCB99109566FA223CC76359A38DC863849E2576833FFC0E
- simulation_summary.json; 1660 bytes; SHA-256 AE849C858B2D4C2EC0C2B73F5DE39756A439F692B85FD74F01D27230585D60F3
- simulation_timesteps.csv; 1608516 bytes; SHA-256 F54A77A0B1B876AAE0FEDAF0D729F8B9094CB775F51EB7238AD187B629990507
- wind_25yr_hourly_generation.csv; 29326700 bytes; SHA-256 351AC21B73F72B693D00050C6E4B34D3B71345C134173875F8BA7B2D764A5C00
- wind_25yr_hourly_generation_new_curve.csv; 18969259 bytes; SHA-256 18C3091BBD13633F979E516EA9862E9638D981FAA46E0D651D64F1DC9519F7F9
- wind_generation_2025_curve_comparison.csv; 1233475 bytes; SHA-256 553B3707E7851F079930A9489183D477F75CF04D9B0C54285311CEEB26F0DC8D

Saved output: simulation_summary.json

```json
{
    "total_load_kwh": 8760000.000000035,
    "total_served_load_kwh": 8760000.000000035,
    "total_unmet_load_kwh": 0.0,
    "total_excess_energy_kwh": 0.0,
    "total_pv_generation_kwh": 0.0,
    "total_wind_generation_kwh": 12268063.127214657,
    "total_grid_import_kwh": 1868582.618350665,
    "total_grid_export_kwh": 5376645.745565338,
    "total_battery_charge_kwh": 0.0,
    "total_battery_discharge_kwh": 0.0,
    "total_battery_discharge_dc_kwh": 0.0,
    "total_battery_throughput_kwh": 0.0,
    "total_inverter_loss_kwh": 0.0,
    "total_rectifier_loss_kwh": 0.0,
    "total_inverter_input_kwh": 0.0,
    "total_inverter_output_kwh": 0.0,
    "total_rectifier_input_kwh": 0.0,
    "total_rectifier_output_kwh": 0.0,
    "renewable_fraction": 0.7866914819234395,
    "annual_capacity_shortage_pct": 0.0,
    "unmet_load_fraction_pct": 0.0,
    "total_capacity_shortage_kwh": 0.0,
    "total_reserve_shortfall_kwh": 0.0,
    "max_reserve_shortfall_kw": 0.0,
    "reserve_shortfall_hours": 0,
    "gross_renewable_fraction": 1.0,
    "direct_renewable_to_load_kwh": 6891417.381649358,
    "renewable_from_battery_to_load_kwh": 0.0,
    "renewable_served_to_load_kwh": 6891417.381649358,
    "final_battery_soc_pct": 0.0,
    "min_battery_soc_pct": 0.0,
    "max_battery_soc_pct": 0.0,
    "final_soh_pct": 100.0,
    "min_effective_capacity_kwh": 0.0,
    "energy_balance": {
        "total_rows": 8760,
        "passed_rows": 8760,
        "failed_rows": 0,
        "max_abs_mismatch_kw": 4.547473508864641e-13,
        "mean_abs_mismatch_kw": 6.693377460607702e-15,
        "tolerance_kw": 1e-06
    }
}
```

Saved output: results_economics.json

```json
{
  "currency_symbol": "\u20b9",
  "project_life_years": 25.0,
  "real_discount_rate_pct": 3.773584905660377,
  "design": {
    "pv_capacity_kw": 0.0,
    "wind_quantity": 1,
    "battery_quantity": 0,
    "converter_capacity_kw": 0.0
  },
  "economics": {
    "direct_capital_cost": 200000000.0,
    "annual_fixed_om_cost": 3000000.0,
    "annual_grid_net_cost": -4984818.923775015,
    "replacement_cost_present_value": 71508037.8231964,
    "salvage_value_present_value": 44563780.36413448,
    "annualized_capital_cost": 12497848.840051487,
    "annualized_total_cost": 12196756.2004304,
    "net_present_cost": 195181688.5693771,
    "levelized_cost_of_energy": 0.8191544454173615,
    "pv_breakdown": {
      "capital": 0.0,
      "replacement_pv": 0.0,
      "om_pv": 0.0,
      "salvage_pv": 0.0
    },
    "wind_breakdown": {
      "capital": 200000000.0,
      "replacement_pv": 71508037.8231964,
      "om_pv": 48008261.876011625,
      "salvage_pv": 44563780.36413448
    },
    "battery_breakdown": {
      "capital": 0.0,
      "replacement_pv": 0.0,
      "om_pv": 0.0,
      "salvage_pv": 0.0
    },
    "converter_breakdown": {
      "capital": 0.0,
      "replacement_pv": 0.0,
      "om_pv": 0.0,
      "salvage_pv": 0.0
    },
    "grid_breakdown": {
      "capital": 0.0,
      "replacement_pv": 0.0,
      "om_pv": -79770830.76569647,
      "salvage_pv": 0.0
    }
  }
}
```

Saved output: optimization_meta.json

```json
{
    "project_name": "karnataka_wind_generation",
    "constraints_used": {
        "max_annual_capacity_shortage_pct": 0.0,
        "min_renewable_fraction_pct": 0.0,
        "reserve_load_pct": 10.0,
        "reserve_annual_peak_pct": 0.0,
        "reserve_solar_pct": 80.0,
        "reserve_wind_pct": 50.0,
        "enforce_operating_reserve": true
    },
    "economic_assumptions_used": {
        "project_life_years": 25.0,
        "real_discount_rate_pct": 3.773584905660377,
        "grid_purchase_price_per_kwh": 6.0,
        "grid_export_price_per_kwh": 3.0
    },
    "total_raw_combinations": 1,
    "total_valid_candidates": 1,
    "total_filtered_out": 0,
    "successful_runs": 1,
    "failed_runs": 0,
    "feasible_candidates": 1,
    "best_solution_summary": {
        "project_name": "karnataka_wind_generation",
        "total_candidates": 1,
        "successful_runs": 1,
        "failed_runs": 0,
        "feasible_candidates": 1,
        "best_feasible": {
            "candidate_id": 1,
            "pv_capacity_kw": 0.0,
            "wind_quantity": 1,
            "battery_quantity": 0,
            "converter_capacity_kw": 0.0,
            "is_feasible": true,
            "failure_reasons": "",
            "annual_capacity_shortage_pct": 0.0,
            "renewable_fraction_pct": 78.66914819234395,
            "net_present_cost": 196243909.72491345,
            "levelized_cost_of_energy": 0.8674712388163438,
            "annualized_total_cost": 12263133.59761339,
            "energy_balance_passes": true
        },
        "lowest_npc": {
            "candidate_id": 1,
            "pv_capacity_kw": 0.0,
            "wind_quantity": 1,
            "battery_quantity": 0,
            "converter_capacity_kw": 0.0,
            "is_feasible": true,
            "failure_reasons": "",
            "annual_capacity_shortage_pct": 0.0,
            "renewable_fraction_pct": 78.66914819234395,
            "net_present_cost": 196243909.72491345,
            "levelized_cost_of_energy": 0.8674712388163438,
            "annualized_total_cost": 12263133.59761339,
            "energy_balance_passes": true
        },
        "lowest_lcoe": {
            "candidate_id": 1,
            "pv_capacity_kw": 0.0,
            "wind_quantity": 1,
            "battery_quantity": 0,
            "converter_capacity_kw": 0.0,
            "is_feasible": true,
            "failure_reasons": "",
            "annual_capacity_shortage_pct": 0.0,
            "renewable_fraction_pct": 78.66914819234395,
            "net_present_cost": 196243909.72491345,
            "levelized_cost_of_energy": 0.8674712388163438,
            "annualized_total_cost": 12263133.59761339,
            "energy_balance_passes": true
        },
        "technical_best": {
            "candidate_id": 1,
            "pv_capacity_kw": 0.0,
            "wind_quantity": 1,
            "battery_quantity": 0,
            "converter_capacity_kw": 0.0,
            "is_feasible": true,
            "failure_reasons": "",
            "annual_capacity_shortage_pct": 0.0,
            "renewable_fraction_pct": 78.66914819234395,
            "net_present_cost": 196243909.72491345,
            "levelized_cost_of_energy": 0.8674712388163438,
            "annualized_total_cost": 12263133.59761339,
            "energy_balance_passes": true
        }
    }
}
```
