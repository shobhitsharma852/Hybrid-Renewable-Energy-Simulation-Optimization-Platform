from __future__ import annotations

# ============================================================
# core/components/config.py
#
# Purpose:
#   Project-level grouping and save/load for all component
#   configurations.
#
# Scope of this file:
#   1. ComponentsConfig root object
#   2. Validation of full component set
#   3. Conversion to/from dictionary
#   4. Save/load helpers for components.json
#
# Why:
#   Each individual component file (pv.py, wind.py, battery.py,
#   converter.py, grid.py) defines only that component.
#   This file groups them together into one project-level object.
# ============================================================

from dataclasses import dataclass, asdict, field
from pathlib import Path
from typing import Any, Dict
import json

from core.components.pv import (
    PVMPPTSettings,
    PVOrientationSettings,
    PVTemperatureSettings,
    PVComponentConfig,
    validate_pv_component,
)
from core.components.wind import (
    WindPowerCurveSettings,
    WindLossSettings,
    WindComponentConfig,
    validate_wind_component,
)
from core.components.battery import (
    BatteryComponentConfig,
    validate_battery_component,
)
from core.components.converter import (
    ConverterComponentConfig,
    validate_converter_component,
)
from core.components.grid import (
    GridComponentConfig,
    validate_grid_component,
)

# PV orientation keys that were removed from the model but may still appear in
# older components.json files. components_from_dict ignores them on load.
REMOVED_PV_ORIENTATION_KEYS = frozenset({"use_clearness_index_cap", "kt_max"})

# Wind keys removed from the model (same purpose). "maintenance" was a single
# unused on/off flag, removed on 1 December 2026.
REMOVED_WIND_KEYS = frozenset({"maintenance"})

# Battery "string_size" (never used: capacity/voltage/currents are per string)
# and converter "parallel_with_ac_generator" (no generator in the model) were
# removed on 1 December 2026.
REMOVED_BATTERY_KEYS = frozenset({"string_size"})
REMOVED_CONVERTER_KEYS = frozenset({"parallel_with_ac_generator"})


# ============================================================
# SECTION 1 — ROOT COMPONENTS OBJECT
# ============================================================

@dataclass(frozen=True)
class ComponentsConfig:
    """
    Full project-level component configuration.

    This groups together all major microgrid components for one project.
    """

    pv: PVComponentConfig = field(default_factory=PVComponentConfig)
    wind: WindComponentConfig = field(default_factory=WindComponentConfig)
    battery: BatteryComponentConfig = field(default_factory=BatteryComponentConfig)
    converter: ConverterComponentConfig = field(default_factory=ConverterComponentConfig)
    grid: GridComponentConfig = field(default_factory=GridComponentConfig)


# ============================================================
# SECTION 2 — PATH HELPERS
# ============================================================

def components_file_path(project_folder: str | Path) -> Path:
    """
    Return the path to components.json inside a project folder.
    """
    return Path(project_folder) / "components.json"


# ============================================================
# SECTION 3 — VALIDATION
# ============================================================

def validate_components_config(cfg: ComponentsConfig) -> None:
    """
    Validate the full project-level components configuration.
    """
    validate_pv_component(cfg.pv)
    validate_wind_component(cfg.wind)
    validate_battery_component(cfg.battery)
    validate_converter_component(cfg.converter)
    validate_grid_component(cfg.grid)


# ============================================================
# SECTION 4 — TO / FROM DICTIONARY
# ============================================================

def components_to_dict(cfg: ComponentsConfig) -> Dict[str, Any]:
    """
    Convert ComponentsConfig to a JSON-serializable dictionary.
    """
    validate_components_config(cfg)
    return asdict(cfg)


def components_from_dict(data: Dict[str, Any]) -> ComponentsConfig:
    """
    Rebuild ComponentsConfig from a dictionary loaded from JSON.
    """

    # ---------------- PV ----------------
    pv_mppt = PVMPPTSettings(**data["pv"]["mppt"])
    # Drop orientation keys that no longer exist so older components.json files
    # still load: the clearness-index cap (use_clearness_index_cap, kt_max) was
    # removed on 1 December 2026 and was off in every project.
    pv_orientation_data = {
        k: v for k, v in data["pv"]["orientation"].items()
        if k not in REMOVED_PV_ORIENTATION_KEYS
    }
    pv_orientation = PVOrientationSettings(**pv_orientation_data)
    pv_temperature = PVTemperatureSettings(**data["pv"]["temperature"])

    pv_data = dict(data["pv"])
    pv_data["mppt"] = pv_mppt
    pv_data["orientation"] = pv_orientation
    pv_data["temperature"] = pv_temperature
    pv = PVComponentConfig(**pv_data)

    # ---------------- WIND ----------------
    wind_power_curve = WindPowerCurveSettings(**data["wind"]["power_curve"])
    wind_losses = WindLossSettings(**data["wind"]["losses"])

    # Drop wind keys that no longer exist so older components.json files still
    # load (see REMOVED_WIND_KEYS).
    wind_data = {k: v for k, v in data["wind"].items() if k not in REMOVED_WIND_KEYS}
    wind_data["power_curve"] = wind_power_curve
    wind_data["losses"] = wind_losses
    wind = WindComponentConfig(**wind_data)

    # ---------------- BATTERY ----------------
    # Removed keys (see REMOVED_BATTERY_KEYS) are dropped so older files load.
    battery = BatteryComponentConfig(**{
        k: v for k, v in data["battery"].items() if k not in REMOVED_BATTERY_KEYS
    })

    # ---------------- CONVERTER ----------------
    converter = ConverterComponentConfig(**{
        k: v for k, v in data["converter"].items() if k not in REMOVED_CONVERTER_KEYS
    })

    # ---------------- GRID ----------------
    grid = GridComponentConfig(**data["grid"])

    cfg = ComponentsConfig(
        pv=pv,
        wind=wind,
        battery=battery,
        converter=converter,
        grid=grid,
    )

    validate_components_config(cfg)
    return cfg


# ============================================================
# SECTION 5 — SAVE / LOAD
# ============================================================

def save_components(cfg: ComponentsConfig, project_folder: str | Path) -> Path:
    """
    Save the full component configuration into components.json.
    """
    validate_components_config(cfg)

    project_folder = Path(project_folder)
    project_folder.mkdir(parents=True, exist_ok=True)

    path = components_file_path(project_folder)
    path.write_text(
        json.dumps(components_to_dict(cfg), indent=2),
        encoding="utf-8",
    )
    return path


def load_components(project_folder: str | Path) -> ComponentsConfig:
    """
    Load the full component configuration from components.json.
    """
    path = components_file_path(project_folder)

    if not path.exists():
        raise FileNotFoundError(f"components.json not found in: {Path(project_folder)}")

    data = json.loads(path.read_text(encoding="utf-8"))
    return components_from_dict(data)