from __future__ import annotations

from dataclasses import dataclass
import math

import pandas as pd

from core.components.config import ComponentsConfig
from core.controller.config import (
    DEFAULT_DISPATCH_STRATEGY,
    DispatchStrategy,
    validate_dispatch_strategy,
)
from core.controller.engine import run_controller_step
from core.optimization.design_point import DesignPoint
from .battery_soc import (
    BatteryState,
    accumulate_cycle_damage,
    apply_capacity_fade,
    compute_arrhenius_calendar_rate,
    compute_temperature_correction_factor,
)
from .pv_model import compute_pv_power_from_resource_row
from .results import (
    SimulationResults,
    SimulationSummary,
    SimulationTimestepRecord,
)
from .wind_model import (
    compute_wind_power_output,
    DEFAULT_REFERENCE_HEIGHT_M,
    DEFAULT_WIND_SHEAR_EXPONENT,
    STANDARD_AIR_DENSITY_KG_PER_M3,
)

EPSILON: float = 1e-9


@dataclass
class SimulationInputs:                            # This dataclass holds all the inputs needed to run a hybrid system simulation. It includes the load and resource data, component configurations, design point, time step, dispatch strategy, and optional geographic information.
    load_df: pd.DataFrame
    resource_df: pd.DataFrame
    components: ComponentsConfig
    design: DesignPoint
    time_step_hours: float = 1.0
    dispatch_strategy: DispatchStrategy | str = DEFAULT_DISPATCH_STRATEGY
    latitude_deg: float | None = None
    longitude_deg: float | None = None
    timezone_offset_hours: float = 0.0


class HybridSystemSimulator:                        # Take all the system inputs and simulate the hybrid renewable-energy system timestep by timestep.
    def __init__(self, inputs: SimulationInputs):
        self.inputs = inputs

    def run(self) -> SimulationResults:
        load_df = self.inputs.load_df.copy()
        resource_df = self.inputs.resource_df.copy()
        components = self.inputs.components
        design = self.inputs.design
        dispatch_strategy = validate_dispatch_strategy(self.inputs.dispatch_strategy)

        if len(load_df) != len(resource_df):
            raise ValueError(
                "Load and resource data must have the same number of timesteps "
                f"before simulation; got load={len(load_df)} and resources={len(resource_df)}"
            )

        n_steps = len(load_df)
        if not math.isfinite(self.inputs.time_step_hours) or self.inputs.time_step_hours <= 0:
            raise ValueError("Simulation timestep must be finite and positive")
        for label, frame in (("Load", load_df), ("Resource", resource_df)):
            if "timestamp" in frame.columns:
                timestamps = pd.to_datetime(frame["timestamp"], errors="raise")
                expected = pd.Timedelta(hours=self.inputs.time_step_hours)
                if timestamps.isna().any() or not timestamps.diff().dropna().eq(expected).all():
                    raise ValueError(f"{label} timestamp spacing does not match simulation timestep")
        timestep_records: list[SimulationTimestepRecord] = []

        # Initialise mutable battery runtime state once, then carry it step-to-step
        # via dispatch.updated_battery_state.  Using a dataclass rather than a bare
        # float means adding new battery physics only requires a new field on
        # BatteryState — no signature changes across the dispatch chain.
        battery_enabled = components.battery.enabled and design.battery_quantity > 0
        initial_soc_pct = (
            components.battery.initial_state_of_charge_pct if battery_enabled else 0.0
        )
        # effective_capacity_kwh starts at nominal (n_strings × kWh_per_string).
        # apply_capacity_fade() reduces this each step as cycling accumulates.
        initial_effective_capacity_kwh = (
            components.battery.nominal_capacity_kwh_per_string * design.battery_quantity
            if battery_enabled
            else 0.0
        )
        battery_state = BatteryState(
            soc_pct=initial_soc_pct,
            effective_capacity_kwh=initial_effective_capacity_kwh,
        )

        # Derive the EFC fade coefficient from lifetime internal-discharge energy.
        # EFC_to_EOL = per-string lifetime throughput / nominal capacity per string.
        # Fade per EFC = replacement degradation limit / EFC_to_EOL.
        # String count cancels because both throughput allowance and capacity scale
        # with the bank size. This calibrates the existing linear fade approximation.
        _rdl = components.battery.replacement_degradation_limit_pct  # shorthand
        eol_soh_pct = 100.0 - _rdl
        nominal_kwh_per_string = components.battery.nominal_capacity_kwh_per_string

        # DoD model (Miner's rule) is active when cycle_life_a > 0.
        # When active it REPLACES the EFC model to avoid double-counting —
        # both models use replacement_degradation_limit_pct as the EOL definition,
        # so enabling both would advance SoH twice as fast for the same cycling.
        use_dod_model = (
            battery_enabled
            and components.battery.cycle_life_a > 0.0
            and components.battery.cycle_life_beta > 0.0
        )

        if use_dod_model:
            # DoD model handles cycle aging — disable EFC fade.
            cycle_fade_pct_per_efc = 0.0

        elif battery_enabled and nominal_kwh_per_string > 0.0 and _rdl > 0.0:
            efc_to_eol = components.battery.throughput_kwh / nominal_kwh_per_string
            cycle_fade_pct_per_efc = _rdl / efc_to_eol if efc_to_eol > 0.0 else 0.0

        else:
            # Battery disabled, zero throughput, or zero degradation limit → no fade.
            cycle_fade_pct_per_efc = 0.0

        # Arrhenius calendar aging: temperature-dependent calendar fade rate.
        # Active when arrhenius_ea_ev > 0 and temperature data exists.
        # Accumulates per-step contributions: Σ rate(T_i) × dt_i / 8760.
        # When disabled, calendar fade is fixed: rate × elapsed_years (computed per step).
        dt = self.inputs.time_step_hours
        has_temperature_column = "temperature" in resource_df.columns
        use_arrhenius = (
            battery_enabled
            and components.battery.arrhenius_ea_ev > 0.0
            and components.battery.calendar_fade_pct_per_year > 0.0
            and has_temperature_column
        )
        cumulative_arrhenius_calendar_pct = 0.0  # running sum for Arrhenius path

        renewable_energy_in_battery_kwh = 0.0                            # We are not considering the current SOC of battery suppose 50% as renewable energy in battery.
        total_direct_renewable_to_load_kwh = 0.0
        total_renewable_from_battery_to_load_kwh = 0.0

        for step_index in range(n_steps):
            load_kw = self._get_load_kw(load_df, step_index)                  #for every timestep, get the load in kW from the load dataframe
            pv_kw = self._get_pv_kw(resource_df, step_index, components)      #for every timestep, get the PV power in kW from the resource dataframe and components configuration
            wind_kw = self._get_wind_kw(resource_df, step_index, components)

            # Save SOC before dispatch — needed for half-cycle direction-reversal detection.
            pre_dispatch_soc_pct = battery_state.soc_pct

            # Read ambient temperature once per step if any thermal feature needs it.
            # Shared by: temperature capacity correction and Arrhenius calendar aging.
            if has_temperature_column and (
                (battery_enabled and components.battery.consider_temperature_effects)
                or use_arrhenius
            ):
                step_temp_c: float | None = float(resource_df.iloc[step_index]["temperature"])
            else:
                step_temp_c = None

            # Idealized reversible temperature availability (not HOMER ASM).
            # This is REVERSIBLE — it adjusts the usable capacity for this hour only.
            # battery_state.effective_capacity_kwh always holds the fade-degraded (permanent)
            # capacity at standard conditions; temp_factor scales it for the current hour.
            unavailable_energy_kwh = 0.0
            if (
                battery_enabled
                and components.battery.consider_temperature_effects
                and step_temp_c is not None
            ):
                temp_factor = compute_temperature_correction_factor(
                    ambient_temperature_c=step_temp_c,
                    d0=components.battery.capacity_temp_d0,
                    d1=components.battery.capacity_temp_d1,
                    d2=components.battery.capacity_temp_d2,
                )
                # Model unavailable capacity as a bottom energy reserve. Preserve
                # that energy outside dispatch; warming makes it accessible again.
                # Unlike proportional energy scaling, this cutoff does not depend
                # on how many timesteps represent the same physical duration.
                unavailable_energy_kwh = min(
                    battery_state.stored_energy_kwh,
                    battery_state.effective_capacity_kwh * (1.0 - temp_factor),
                )
                dispatch_battery_state = BatteryState(
                    soc_pct=battery_state.soc_pct,
                    stored_energy_kwh=battery_state.stored_energy_kwh - unavailable_energy_kwh,
                    effective_capacity_kwh=battery_state.effective_capacity_kwh - unavailable_energy_kwh,
                    cumulative_throughput_kwh=battery_state.cumulative_throughput_kwh,
                    soh_pct=battery_state.soh_pct,
                    cumulative_cycle_damage=battery_state.cumulative_cycle_damage,
                    half_cycle_soc_pct=battery_state.half_cycle_soc_pct,
                    half_cycle_direction=battery_state.half_cycle_direction,
                )
            else:
                temp_factor = 1.0
                dispatch_battery_state = battery_state

            dispatch = run_controller_step(
                load_kw=load_kw,
                pv_kw=pv_kw,
                wind_kw=wind_kw,
                # Pass the full BatteryState object instead of a bare SOC float.
                # dispatch.updated_battery_state carries the new SOC, cumulative throughput,
                # and any other per-step state back out to the next iteration.
                battery_state=dispatch_battery_state,
                battery_config=components.battery,
                converter_config=components.converter,
                grid_config=components.grid,
                selected_battery_quantity=design.battery_quantity,
                selected_converter_capacity_kw=design.converter_capacity_kw,
                time_step_hours=self.inputs.time_step_hours,
                dispatch_strategy=dispatch_strategy,
            )

            # Restore total energy, including the untouched temperature reserve.
            post_dispatch = dispatch.updated_battery_state
            battery_state = BatteryState(
                soc_pct=post_dispatch.soc_pct,
                stored_energy_kwh=post_dispatch.stored_energy_kwh + unavailable_energy_kwh,
                effective_capacity_kwh=battery_state.effective_capacity_kwh,
                cumulative_throughput_kwh=post_dispatch.cumulative_throughput_kwh,
                soh_pct=battery_state.soh_pct,
                # Carry cycle damage tracking fields; accumulate_cycle_damage() updates them next.
                cumulative_cycle_damage=battery_state.cumulative_cycle_damage,
                half_cycle_soc_pct=battery_state.half_cycle_soc_pct,
                half_cycle_direction=battery_state.half_cycle_direction,
            )

            # Step 2a: accumulate DoD-based cycle damage (Miner's rule half-cycle tracking).
            # Only runs when cycle_life_a > 0 — otherwise fast-path skipped in battery_soc.
            # Detects direction reversals using the pre-dispatch SOC as the half-cycle endpoint.
            if use_dod_model:
                battery_state = accumulate_cycle_damage(
                    battery_state=battery_state,
                    soc_before_step=pre_dispatch_soc_pct,
                    battery_charge_kw=dispatch.battery_charge_kw,
                    battery_discharge_kw=dispatch.battery_discharge_kw,
                    cycle_life_a=components.battery.cycle_life_a,
                    cycle_life_beta=components.battery.cycle_life_beta,
                )

            # Step 2b: apply capacity fade.
            # Fade is applied AFTER throughput is updated so the current step's
            # cycling damage is reflected immediately.

            # --- Calendar fade accumulation ---
            # Arrhenius path: scale the base rate by exp(Ea/kB × (1/T_ref − 1/T)) each step.
            # Fixed-rate path: rate × elapsed_years (computed fresh from step_index).
            if use_arrhenius and step_temp_c is not None:
                step_rate = compute_arrhenius_calendar_rate(
                    base_calendar_fade_pct_per_year=components.battery.calendar_fade_pct_per_year,
                    ambient_temperature_c=step_temp_c,
                    activation_energy_ev=components.battery.arrhenius_ea_ev,
                    reference_temperature_c=components.battery.temperature_reference_c,
                )
                cumulative_arrhenius_calendar_pct += step_rate * dt / 8760.0
                cumulative_calendar_fade_pct = cumulative_arrhenius_calendar_pct
            else:
                elapsed_years = (step_index + 1) * dt / 8760.0
                cumulative_calendar_fade_pct = (
                    components.battery.calendar_fade_pct_per_year * elapsed_years
                )

            # DoD fade: maps Miner's cumulative damage (0 → 1.0) onto the capacity
            # loss scale defined by replacement_degradation_limit_pct (_rdl).
            # When cumulative_cycle_damage = 1.0 the battery has reached end of life
            # by cycling, and dod_fade_pct equals _rdl (typically 20%) — meaning the
            # battery has lost exactly replacement_degradation_limit_pct of its capacity.
            # Formula: dod_fade_pct = cumulative_cycle_damage × replacement_degradation_limit_pct
            dod_fade_pct = (
                battery_state.cumulative_cycle_damage * _rdl
                if use_dod_model else 0.0
            )
            energy_before_fade_kwh = battery_state.stored_energy_kwh
            battery_state = apply_capacity_fade(
                battery_state=battery_state,
                nominal_capacity_kwh=initial_effective_capacity_kwh,
                end_of_life_soh_pct=eol_soh_pct,
                # EFC cycle fade rate (0.0 when DoD model is active — they're alternatives).
                capacity_fade_pct_per_efc=cycle_fade_pct_per_efc,
                # Calendar fade total (accumulated from simulation start).
                # Arrhenius: integrates rate(T) × dt over all past steps.
                # Fixed rate: rate × elapsed_years.
                cumulative_calendar_fade_pct=cumulative_calendar_fade_pct,
                # DoD-weighted cycle damage mapped to % fade via replacement_degradation_limit_pct.
                dod_fade_pct=dod_fade_pct,
            )
            dt = self.inputs.time_step_hours

            direct_renewable_to_load_kwh = (
                dispatch.wind_to_load_kw + dispatch.pv_to_load_ac_kw
            ) * dt
            total_direct_renewable_to_load_kwh += direct_renewable_to_load_kwh

            renewable_energy_in_battery_kwh += dispatch.renewable_charge_stored_kwh


            #This function is not of use of now , but when we will add Genset or any other dispatch strategies like the Cycle charging then we will fill the battery with the non renewable energy also , so at that time just to know that what is the percentage of renewable discharge happening from the battery.       
            renewable_battery_discharge_kwh = 0.0    # here we have not considered the initial soc as the renewable energy in battery as we don't know that is it from renewable or non renewable source
            if (
                dispatch.battery_energy_removed_kwh > EPSILON
                and dispatch.battery_discharge_kw > EPSILON
            ):
                renewable_share_in_removed_energy = min(
                    1.0,
                    renewable_energy_in_battery_kwh / dispatch.battery_energy_removed_kwh,
                )

                renewable_battery_discharge_kwh = (
                    dispatch.battery_discharge_kw * dt * renewable_share_in_removed_energy
                )

                renewable_energy_in_battery_kwh -= (                        # after discharing the battery how much renewable energy is left in the battery we are calculating here.
                    dispatch.battery_energy_removed_kwh
                    * renewable_share_in_removed_energy
                )
                renewable_energy_in_battery_kwh = max(
                    0.0,
                    renewable_energy_in_battery_kwh,
                )

            total_renewable_from_battery_to_load_kwh += renewable_battery_discharge_kwh

            timestep_records.append(
                SimulationTimestepRecord(
                    step_index=step_index,
                    timestamp=self._get_step_timestamp(load_df, resource_df, step_index),
                    load_kw=load_kw,
                    pv_kw=pv_kw,
                    wind_kw=wind_kw,
                    renewable_kw=dispatch.renewable_kw,
                    served_load_kw=dispatch.served_load_kw,
                    excess_energy_kw=dispatch.excess_energy_kw,
                    unmet_load_kw=dispatch.unmet_load_kw,
                    battery_charge_kw=dispatch.battery_charge_kw,
                    battery_discharge_kw=dispatch.battery_discharge_kw,
                    battery_discharge_dc_kw=dispatch.battery_discharge_dc_kw,
                    battery_internal_discharge_kwh=dispatch.battery_energy_removed_kwh,
                    # Post-fade SOC: capacity may have shrunk since dispatch ran,
                    # so the SOC% is recalculated by apply_capacity_fade to keep
                    # the stored-energy accounting consistent.
                    battery_soc_pct=battery_state.soc_pct,
                    grid_import_kw=dispatch.grid_import_kw,
                    grid_export_kw=dispatch.grid_export_kw,
                    inverter_loss_kw=dispatch.inverter_loss_kw,
                    rectifier_loss_kw=dispatch.rectifier_loss_kw,
                    inverter_input_dc_kw=dispatch.inverter_input_dc_kw,
                    inverter_output_ac_kw=dispatch.inverter_output_ac_kw,
                    rectifier_input_ac_kw=dispatch.rectifier_input_ac_kw,
                    rectifier_output_dc_kw=dispatch.rectifier_output_dc_kw,
                    # Battery health — taken from post-fade battery_state so the
                    # timestep DataFrame captures the degradation curve over the year.
                    # effective_capacity_kwh drifts down from nominal as SoH falls.
                    effective_capacity_kwh=battery_state.effective_capacity_kwh,
                    soh_pct=battery_state.soh_pct,
                    battery_stored_energy_kwh=battery_state.stored_energy_kwh,
                    battery_degradation_energy_adjustment_kwh=(
                        energy_before_fade_kwh - battery_state.stored_energy_kwh
                    ),
                    battery_temperature_unavailable_kwh=min(
                        battery_state.stored_energy_kwh,
                        battery_state.effective_capacity_kwh * (1.0 - temp_factor),
                    ),
                )
            )

        summary = self._build_summary(
            timestep_records=timestep_records,
            total_direct_renewable_to_load_kwh=total_direct_renewable_to_load_kwh,
            total_renewable_from_battery_to_load_kwh=total_renewable_from_battery_to_load_kwh,
        )

        return SimulationResults(
            timestep_records=timestep_records,
            summary=summary,
        )

    def _get_step_timestamp(
        self,
        load_df: pd.DataFrame,
        resource_df: pd.DataFrame,
        step_index: int,
    ) -> pd.Timestamp | None:
        if "timestamp" in load_df.columns:
            return pd.Timestamp(load_df.iloc[step_index]["timestamp"])
        if "timestamp" in resource_df.columns:
            return pd.Timestamp(resource_df.iloc[step_index]["timestamp"])
        return None

    def _get_load_kw(self, load_df: pd.DataFrame, step_index: int) -> float:
        if "load_kw" in load_df.columns:
            return float(load_df.iloc[step_index]["load_kw"])
        if "load" in load_df.columns:
            return float(load_df.iloc[step_index]["load"])
        raise ValueError("Load dataframe must contain 'load_kw' or 'load' column.")

    def _get_pv_kw(
        self,
        resource_df: pd.DataFrame,
        step_index: int,
        components: ComponentsConfig,
    ) -> float:
        if not components.pv.enabled:
            return 0.0

        selected_pv_capacity_kw = max(0.0, float(self.inputs.design.pv_capacity_kw))
        if selected_pv_capacity_kw <= 0.0:
            return 0.0

        row = resource_df.iloc[step_index]       

        result = compute_pv_power_from_resource_row(
            resource_row=row,
            pv_config=components.pv,
            selected_capacity_kw=selected_pv_capacity_kw,
            latitude_deg=self.inputs.latitude_deg,
            longitude_deg=self.inputs.longitude_deg,
            timezone_offset_hours=self.inputs.timezone_offset_hours,
            # Solar geometry is timestep-dependent (interval centre + Ḡ_o window).
            # Without this the PV chain silently assumes hourly for sub-hourly runs.
            time_step_hours=self.inputs.time_step_hours,
        )

        return result.net_power_kw

    def _get_wind_kw(
        self,
        resource_df: pd.DataFrame,
        step_index: int,
        components: ComponentsConfig,
    ) -> float:
        if not components.wind.enabled:
            return 0.0

        quantity = max(0, int(self.inputs.design.wind_quantity))
        if quantity <= 0:
            return 0.0

        row = resource_df.iloc[step_index]

        wind_speed_ref_mps = (
            float(row["ws50m"])
            if "ws50m" in resource_df.columns
            else 0.0
        )

        # Air density: only apply temperature correction if the flag is enabled
        if components.wind.consider_temperature_effects and "temperature" in resource_df.columns:
            temperature_c = float(row["temperature"])
            air_density_kg_per_m3 = STANDARD_AIR_DENSITY_KG_PER_M3 * (288.15 / (temperature_c + 273.15))
        else:
            air_density_kg_per_m3 = STANDARD_AIR_DENSITY_KG_PER_M3

        speed_points = components.wind.power_curve.wind_speed_points_mps
        power_points = components.wind.power_curve.power_output_points_kw
        losses = components.wind.losses

        result = compute_wind_power_output(
            wind_speed_ref_mps=wind_speed_ref_mps,
            quantity=quantity,
            hub_height_m=components.wind.hub_height_m,
            speed_points=speed_points,
            power_points=power_points,
            reference_height_m=DEFAULT_REFERENCE_HEIGHT_M,
            shear_exponent=DEFAULT_WIND_SHEAR_EXPONENT,
            air_density_kg_per_m3=air_density_kg_per_m3,
            availability_losses_pct=losses.availability_losses_pct,
            turbine_performance_losses_pct=losses.turbine_performance_losses_pct,
            environmental_losses_pct=losses.environmental_losses_pct,
            other_losses_pct=losses.other_losses_pct,
            wake_effects_losses_pct=losses.wake_effects_losses_pct,
            electrical_losses_pct=losses.electrical_losses_pct,
            curtailment_losses_pct=losses.curtailment_losses_pct,
        )

        return result.net_total_output_kw

    def _build_summary(
        self,
        *,
        timestep_records: list[SimulationTimestepRecord],
        total_direct_renewable_to_load_kwh: float,
        total_renewable_from_battery_to_load_kwh: float,
    ) -> SimulationSummary:
        summary = SimulationSummary()
        dt = self.inputs.time_step_hours

        for r in timestep_records:
            summary.total_load_kwh += r.load_kw * dt
            summary.total_served_load_kwh += r.served_load_kw * dt
            summary.total_unmet_load_kwh += r.unmet_load_kw * dt
            summary.total_excess_energy_kwh += r.excess_energy_kw * dt
            summary.total_pv_generation_kwh += r.pv_kw * dt
            summary.total_wind_generation_kwh += r.wind_kw * dt
            summary.total_grid_import_kwh += r.grid_import_kw * dt
            summary.total_grid_export_kwh += r.grid_export_kw * dt
            summary.total_battery_charge_kwh += r.battery_charge_kw * dt
            summary.total_battery_discharge_kwh += r.battery_discharge_kw * dt
            summary.total_battery_discharge_dc_kwh += r.battery_discharge_dc_kw * dt
            summary.total_inverter_loss_kwh += r.inverter_loss_kw * dt
            summary.total_rectifier_loss_kwh += r.rectifier_loss_kw * dt
            summary.total_inverter_input_kwh += r.inverter_input_dc_kw * dt
            summary.total_inverter_output_kwh += r.inverter_output_ac_kw * dt
            summary.total_rectifier_input_kwh += r.rectifier_input_ac_kw * dt
            summary.total_rectifier_output_kwh += r.rectifier_output_dc_kw * dt
            # Same internal-discharge energy as the runtime aging counter.
            summary.total_battery_throughput_kwh += r.battery_internal_discharge_kwh

        if summary.total_load_kwh > EPSILON:
            summary.unmet_load_fraction_pct = (
                summary.total_unmet_load_kwh / summary.total_load_kwh
            ) * 100.0
        else:
            summary.unmet_load_fraction_pct = 0.0

        # The simulator itself has no project reserve constraints, so this
        # baseline shortage equals unmet load. Project runs and optimization
        # overwrite it with the full HOMER-style shortage after reserve checks.
        summary.total_capacity_shortage_kwh = summary.total_unmet_load_kwh
        summary.annual_capacity_shortage_pct = summary.unmet_load_fraction_pct

        if timestep_records:
            battery_soc_values = [float(r.battery_soc_pct) for r in timestep_records]
            summary.final_battery_soc_pct = battery_soc_values[-1]
            summary.min_battery_soc_pct = min(battery_soc_values)
            summary.max_battery_soc_pct = max(battery_soc_values)

            # Battery health — populated from SimulationTimestepRecord fields written by
            # apply_capacity_fade() each step.  Useful for multi-year projects to show
            # how much calendar and cycling degradation occurred over the simulated period.
            soh_values = [float(r.soh_pct) for r in timestep_records]
            cap_values = [float(r.effective_capacity_kwh) for r in timestep_records]
            summary.final_soh_pct = soh_values[-1]
            summary.min_effective_capacity_kwh = min(cap_values)

        gross_renewable_generation_kwh = (
            summary.total_pv_generation_kwh + summary.total_wind_generation_kwh
        )

        if summary.total_served_load_kwh > 0:
            gross_renewable_fraction = min(
                1.0,
                gross_renewable_generation_kwh / summary.total_served_load_kwh,
            )
        else:
            gross_renewable_fraction = 0.0
            

        renewable_served_to_load_kwh = (
            total_direct_renewable_to_load_kwh
            + total_renewable_from_battery_to_load_kwh
        )

        if summary.total_served_load_kwh > 0:
            effective_renewable_fraction = min(
                1.0,
                renewable_served_to_load_kwh / summary.total_served_load_kwh,
            )
        else:
            effective_renewable_fraction = 0.0

        summary.renewable_fraction = effective_renewable_fraction
        summary.gross_renewable_fraction = gross_renewable_fraction
        summary.direct_renewable_to_load_kwh = total_direct_renewable_to_load_kwh
        summary.renewable_from_battery_to_load_kwh = total_renewable_from_battery_to_load_kwh
        summary.renewable_served_to_load_kwh = renewable_served_to_load_kwh

        return summary
