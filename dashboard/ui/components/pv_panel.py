import streamlit as st

from dashboard.ui.feature_flags import (
    SHOW_INSOLARE_OPTIMIZER_UI,
    SHOW_PV_MPPT_UI,
    SHOW_PV_TRACKING_OPTIONS,
)
from dashboard.ui.formatting import formatted_number_input
from core.components.pv import (
    PVMPPTSettings,
    PVOrientationSettings,
    PVTemperatureSettings,
    PVComponentConfig,
    validate_pv_component,
)


def _parse_float_list(text: str) -> list[float]:
    values: list[float] = []
    for item in text.split(","):
        cleaned = item.strip()
        if not cleaned:
            continue
        values.append(float(cleaned))
    return values


def render_pv_component_panel(currency_symbol: str = "₹") -> None:

    st.header("☀️ Solar PV")

    # ---------------------------------------------------------
    # BASIC SETTINGS
    # ---------------------------------------------------------
    st.subheader("Basic Settings")

    c1, c2 = st.columns(2)

    with c1:

        enabled = st.checkbox(
            "Enable PV",
            value=st.session_state.get("ui_pv_enabled", False),
            key="ui_pv_enabled",
        )

        if SHOW_INSOLARE_OPTIMIZER_UI:
            _sizing_mode_idx = 0 if st.session_state.get("ui_pv_use_search_space", True) else 1
            _sizing_mode = st.radio(
                "Sizing Mode",
                ["Discrete Options", "InSolare Optimizer"],
                index=_sizing_mode_idx,
                horizontal=True,
                key="ui_pv_sizing_mode",
            )
            use_search_space = (_sizing_mode == "Discrete Options")
        else:
            use_search_space = True
        st.session_state["ui_pv_use_search_space"] = use_search_space

        if use_search_space:
            capacity_kw_options_text = st.text_input(
                "PV Capacity Options (kW)",
                value="0, 1000, 2000, 3000",
                key="ui_pv_capacity_kw_options_text",
            )
        else:
            capacity_kw_options_text = st.session_state.get("ui_pv_capacity_kw_options_text", "0, 1000")
            set_limits = st.checkbox(
                "Set Limits",
                value=st.session_state.get("ui_pv_optimizer_set_limits", False),
                key="ui_pv_optimizer_set_limits",
            )
            if set_limits:
                _ol, _ou = st.columns(2)
                with _ol:
                    st.number_input(
                        "Minimum (kW)",
                        min_value=0.0,
                        value=float(st.session_state.get("ui_pv_optimizer_kw_min", 0.0)),
                        step=100.0,
                        key="ui_pv_optimizer_kw_min",
                    )
                with _ou:
                    st.number_input(
                        "Maximum (kW)",
                        min_value=0.0,
                        value=float(st.session_state.get("ui_pv_optimizer_kw_max", 15000.0)),
                        step=100.0,
                        key="ui_pv_optimizer_kw_max",
                    )

        derating_factor = st.number_input(
            "Derating Factor",
            min_value=0.01,
            max_value=1.0,
            value=0.80,
            step=0.01,
            key="ui_pv_derating_factor",
        )

    with c2:

        capital_cost_per_kw = formatted_number_input(
            f"Capital Cost per kW ({currency_symbol})",
            key="ui_pv_capital_cost_per_kw",
            min_value=0.0,
            value=2500.0,
        )

        replacement_cost_per_kw = formatted_number_input(
            f"Replacement Cost per kW ({currency_symbol})",
            key="ui_pv_replacement_cost_per_kw",
            min_value=0.0,
            value=2500.0,
        )

        om_cost_per_kw_per_year = formatted_number_input(
            f"O&M Cost per kW per Year ({currency_symbol})",
            key="ui_pv_om_cost_per_kw_per_year",
            min_value=0.0,
            value=10.0,
        )

        lifetime_years = st.number_input(
            "Lifetime (years)",
            min_value=1,
            value=25,
            key="ui_pv_lifetime_years",
        )

        bus = st.selectbox(
            "Bus",
            ["DC", "AC"],
            index=0,
            key="ui_pv_bus",
        )

    # ---------------------------------------------------------
    # ADVANCED SETTINGS
    # ---------------------------------------------------------
    st.subheader("Advanced Settings")

    # ------------------ MPPT ------------------
    # Hidden behind SHOW_PV_MPPT_UI (see dashboard/ui/feature_flags.py): MPPT is
    # not yet used by the simulation or the NPC. While hidden, the variables the
    # Validate button needs fall back to the PVMPPTSettings defaults.

    _default_mppt = PVMPPTSettings()
    mppt_enabled = _default_mppt.enabled
    mppt_lifetime_years = _default_mppt.lifetime_years
    mppt_sizing_mode = _default_mppt.sizing_mode
    pv_to_conv_ratio_options_text = ", ".join(str(v) for v in _default_mppt.pv_to_conv_ratio_options)
    mppt_capacity_kw_options_text = ", ".join(str(v) for v in _default_mppt.capacity_kw_options)
    mppt_efficiency_pct = _default_mppt.efficiency_pct
    use_efficiency_table = _default_mppt.use_efficiency_table

    if SHOW_PV_MPPT_UI:
        with st.expander("MPPT Settings"):

            mppt_enabled = st.checkbox(
                "Enable MPPT",
                value=st.session_state.get("ui_pv_mppt_enabled", False),
                key="ui_pv_mppt_enabled",
            )

            mppt_lifetime_years = st.number_input(
                "MPPT Lifetime (years)",
                min_value=1,
                value=15,
                key="ui_pv_mppt_lifetime_years",
            )

            mppt_sizing_mode = st.selectbox(
                "MPPT Sizing Mode",
                ["ratio", "capacity"],
                index=0,
                key="ui_pv_mppt_sizing_mode",
            )

            pv_to_conv_ratio_options_text = st.text_input(
                "PV-to-Converter Ratio Options",
                value="1.0",
                key="ui_pv_pv_to_conv_ratio_options_text",
            )

            mppt_capacity_kw_options_text = st.text_input(
                "MPPT Capacity Options (kW)",
                value="1.0",
                key="ui_pv_mppt_capacity_kw_options_text",
            )

            mppt_efficiency_pct = st.number_input(
                "MPPT Efficiency (%)",
                min_value=0.01,
                max_value=100.0,
                value=95.0,
                key="ui_pv_mppt_efficiency_pct",
            )

            use_efficiency_table = st.checkbox(
                "Use Efficiency Table",
                value=st.session_state.get("ui_pv_use_efficiency_table", False),
                key="ui_pv_use_efficiency_table",
            )

    # ------------------ ORIENTATION ------------------

    with st.expander("Orientation Settings", expanded=False):

        orientation_enabled = st.checkbox(
            "Enable Orientation Model",
            value=st.session_state.get("ui_pv_orientation_enabled", True),
            key="ui_pv_orientation_enabled",
        )

        ground_reflectance_pct = st.number_input(
            "Ground Reflectance (%)",
            min_value=0.0,
            max_value=100.0,
            value=20.0,
            key="ui_pv_ground_reflectance_pct",
        )

        # Tracking choices are gated by SHOW_PV_TRACKING_OPTIONS: the PV model
        # only computes fixed panels today, so while the flag is False only
        # "no_tracking" is offered. A project saved earlier with single/dual
        # axis is shown (and saved) as no_tracking — it already produced
        # fixed-panel results, so this changes no numbers.
        if SHOW_PV_TRACKING_OPTIONS:
            tracking_options = ["no_tracking", "single_axis", "dual_axis"]
        else:
            tracking_options = ["no_tracking"]
        if st.session_state.get("ui_pv_tracking_system") not in tracking_options:
            st.session_state["ui_pv_tracking_system"] = tracking_options[0]

        tracking_system = st.selectbox(
            "Tracking System",
            tracking_options,
            key="ui_pv_tracking_system",
        )

        use_default_slope = st.checkbox(
            "Use Default Slope",
            value=st.session_state.get("ui_pv_use_default_slope", True),
            key="ui_pv_use_default_slope",
        )

        panel_slope_deg = st.number_input(
            "Panel Slope (deg)",
            min_value=0.0,
            max_value=90.0,
            value=25.0,
            disabled=use_default_slope,
            key="ui_pv_panel_slope_deg",
        )

        use_default_azimuth = st.checkbox(
            "Use Default Azimuth",
            value=st.session_state.get("ui_pv_use_default_azimuth", True),
            key="ui_pv_use_default_azimuth",
        )
        panel_azimuth_deg = st.number_input(
            "Panel Azimuth (deg)",
            min_value=-180.0,
            max_value=180.0,
            value=180.0,
            disabled=use_default_azimuth,
            key="ui_pv_panel_azimuth_deg",
        )
        # (The "Use Clearness Index Cap" / "Kt Max" inputs were removed on
        # 1 December 2026 — see the note in core/components/pv.py.)

    # ------------------ TEMPERATURE ------------------

    with st.expander("Temperature Settings", expanded=False):

        temperature_enabled = st.checkbox(
            "Enable Temperature Model",
            value=st.session_state.get("ui_pv_temperature_enabled", True),
            key="ui_pv_temperature_enabled",
        )

        temperature_coefficient_pct_per_degC = st.number_input(
            "Temperature Coefficient (% per °C)",
            min_value=-5.0,
            max_value=1.0,
            value=-0.5,
            key="ui_pv_temperature_coefficient_pct_per_degC",
        )

        nominal_operating_cell_temp_c = st.number_input(
            "NOCT (°C)",
            min_value=1.0,
            value=45.0,
            key="ui_pv_nominal_operating_cell_temp_c",
        )

        efficiency_stc_pct = st.number_input(
            "Efficiency at STC (%)",
            min_value=0.01,
            max_value=100.0,
            value=13.0,
            key="ui_pv_efficiency_stc_pct",
        )

    # ---------------------------------------------------------
    # VALIDATE CONFIG
    # ---------------------------------------------------------

    st.divider()

    if st.button("Validate PV Configuration"):

        try:

            capacity_kw_options = _parse_float_list(capacity_kw_options_text)
            pv_to_conv_ratio_options = _parse_float_list(pv_to_conv_ratio_options_text)
            mppt_capacity_kw_options = _parse_float_list(mppt_capacity_kw_options_text)

            mppt = PVMPPTSettings(
                enabled=mppt_enabled,
                lifetime_years=mppt_lifetime_years,
                sizing_mode=mppt_sizing_mode,
                pv_to_conv_ratio_options=pv_to_conv_ratio_options,
                capacity_kw_options=mppt_capacity_kw_options,
                efficiency_pct=mppt_efficiency_pct,
                use_efficiency_table=use_efficiency_table,
            )

            orientation = PVOrientationSettings(
                enabled=orientation_enabled,
                ground_reflectance_pct=ground_reflectance_pct,
                tracking_system=tracking_system,
                use_default_slope=use_default_slope,
                panel_slope_deg=None if use_default_slope else panel_slope_deg,
                use_default_azimuth=use_default_azimuth,
                panel_azimuth_deg=None if use_default_azimuth else panel_azimuth_deg,
            )

            temperature = PVTemperatureSettings(
                enabled=temperature_enabled,
                temperature_coefficient_pct_per_degC=temperature_coefficient_pct_per_degC,
                nominal_operating_cell_temp_c=nominal_operating_cell_temp_c,
                efficiency_stc_pct=efficiency_stc_pct,
            )

            pv = PVComponentConfig(
                enabled=enabled,
                use_search_space=use_search_space,
                capacity_kw_options=capacity_kw_options,
                capital_cost_per_kw=capital_cost_per_kw,
                replacement_cost_per_kw=replacement_cost_per_kw,
                om_cost_per_kw_per_year=om_cost_per_kw_per_year,
                lifetime_years=lifetime_years,
                derating_factor=derating_factor,
                bus=bus,
                mppt=mppt,
                orientation=orientation,
                temperature=temperature,
            )

            validate_pv_component(pv)

            st.success("PV configuration is valid.")
            with st.expander("Preview PV Configuration", expanded=False):
                st.json(pv.__dict__)

        except Exception as e:

            st.error(f"PV configuration validation failed: {e}")

def build_pv_component_from_state(
    *,
    enabled: bool,
    use_search_space: bool,
    capacity_kw_options_text: str,
    capital_cost_per_kw: float,
    replacement_cost_per_kw: float,
    om_cost_per_kw_per_year: float,
    lifetime_years: int,
    derating_factor: float,
    bus: str,
    mppt_enabled: bool,
    mppt_lifetime_years: int,
    mppt_sizing_mode: str,
    pv_to_conv_ratio_options_text: str,
    mppt_capacity_kw_options_text: str,
    mppt_efficiency_pct: float,
    use_efficiency_table: bool,
    orientation_enabled: bool,
    ground_reflectance_pct: float,
    tracking_system: str,
    use_default_slope: bool,
    panel_slope_deg: float,
    use_default_azimuth: bool,
    panel_azimuth_deg: float,
    temperature_enabled: bool,
    temperature_coefficient_pct_per_degC: float,
    nominal_operating_cell_temp_c: float,
    efficiency_stc_pct: float,
) -> PVComponentConfig:
    capacity_kw_options = _parse_float_list(capacity_kw_options_text)
    pv_to_conv_ratio_options = _parse_float_list(pv_to_conv_ratio_options_text)
    mppt_capacity_kw_options = _parse_float_list(mppt_capacity_kw_options_text)

    mppt = PVMPPTSettings(
        enabled=mppt_enabled,
        lifetime_years=int(mppt_lifetime_years),
        sizing_mode=mppt_sizing_mode,
        pv_to_conv_ratio_options=pv_to_conv_ratio_options,
        capacity_kw_options=mppt_capacity_kw_options,
        efficiency_pct=float(mppt_efficiency_pct),
        use_efficiency_table=use_efficiency_table,
    )

    orientation = PVOrientationSettings(
        enabled=orientation_enabled,
        ground_reflectance_pct=float(ground_reflectance_pct),
        tracking_system=tracking_system,
        use_default_slope=use_default_slope,
        panel_slope_deg=None if use_default_slope else float(panel_slope_deg),
        use_default_azimuth=use_default_azimuth,
        panel_azimuth_deg=None if use_default_azimuth else float(panel_azimuth_deg),
    )

    temperature = PVTemperatureSettings(
        enabled=temperature_enabled,
        temperature_coefficient_pct_per_degC=float(temperature_coefficient_pct_per_degC),
        nominal_operating_cell_temp_c=float(nominal_operating_cell_temp_c),
        efficiency_stc_pct=float(efficiency_stc_pct),
    )

    return PVComponentConfig(
        enabled=enabled,
        use_search_space=use_search_space,
        capacity_kw_options=capacity_kw_options,
        capital_cost_per_kw=float(capital_cost_per_kw),
        replacement_cost_per_kw=float(replacement_cost_per_kw),
        om_cost_per_kw_per_year=float(om_cost_per_kw_per_year),
        lifetime_years=int(lifetime_years),
        derating_factor=float(derating_factor),
        bus=bus,
        mppt=mppt,
        orientation=orientation,
        temperature=temperature,
    )
