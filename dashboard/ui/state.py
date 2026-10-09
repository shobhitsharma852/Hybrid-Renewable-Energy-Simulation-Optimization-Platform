from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
import streamlit as st

PROJECTS_DIR = Path("projects")

# The active project is mirrored into the page URL (?project=<folder>). Streamlit
# session state is lost on a browser refresh, a dropped connection, a server
# restart or a new tab, and every page then fell back to the first project in
# the list. The URL survives all of those and, unlike a file on the server, is
# private to each user's browser.
PROJECT_QUERY_PARAM = "project"


@dataclass
class UiState:
    project_name: str = ""
    project_folder: str = ""  # str for Streamlit state safety


def _existing_project_name(name: object) -> str | None:
    """Return `name` only if it is the plain folder name of an existing project.

    The value comes from the URL, so anything that is not a bare folder name
    (path separators, "..", drive letters) must never reach the filesystem.
    """
    if not isinstance(name, str) or not name or name in (".", ".."):
        return None
    if name != Path(name).name:
        return None
    return name if (PROJECTS_DIR / name / "project.json").is_file() else None


def _sync_project_to_url(ui: UiState) -> None:
    name = Path(ui.project_folder).name if ui.project_folder else ""
    if name and st.query_params.get(PROJECT_QUERY_PARAM) != name:
        st.query_params[PROJECT_QUERY_PARAM] = name


def get_state() -> UiState:
    if "ui_state" not in st.session_state:
        ui = UiState()
        restored = _existing_project_name(st.query_params.get(PROJECT_QUERY_PARAM))
        if restored:
            ui.project_name = restored
            ui.project_folder = str(PROJECTS_DIR / restored)
        st.session_state["ui_state"] = ui
    ui = st.session_state["ui_state"]
    # Pages that navigate away drop the URL parameter; re-adding it here keeps
    # a refresh on any page on the same project.
    _sync_project_to_url(ui)
    return ui


def set_active_project(name: str) -> Path:
    name = name.strip()
    clean = "".join(ch if ch.isalnum() or ch in ("-", "_") else "_" for ch in name)
    folder = PROJECTS_DIR / clean
    folder.mkdir(parents=True, exist_ok=True)
    ui = get_state()
    ui.project_name = name
    ui.project_folder = str(folder)
    _sync_project_to_url(ui)
    return folder

def active_project_folder() -> Path | None:
    ui = get_state()
    if not ui.project_folder:
        return None
    return Path(ui.project_folder)


def active_project_name() -> str:
    """Returns the folder name of the active project (matches entries in _list_projects())."""
    ui = get_state()
    if ui.project_folder:
        return Path(ui.project_folder).name
    return ""


def set_active_project_folder_name(folder_name: str) -> None:
    """Persist a project chosen by folder name back into shared state."""
    ui = get_state()
    ui.project_name = folder_name
    ui.project_folder = str(PROJECTS_DIR / folder_name)
    _sync_project_to_url(ui)
