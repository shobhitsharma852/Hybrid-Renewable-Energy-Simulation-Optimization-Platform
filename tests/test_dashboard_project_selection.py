"""The active project must survive a lost Streamlit session (refresh, reconnect, new tab).

Session state is empty in a new session, so every page used to fall back to the
first project in the list. The active project is now mirrored into ?project=...
"""
from __future__ import annotations

import pytest
from streamlit.testing.v1 import AppTest

from dashboard.ui import state as ui_state


def _show_active_project() -> None:
    import streamlit as st
    from dashboard.ui.state import active_project_folder, active_project_name

    st.write(f"name={active_project_name()}")
    st.write(f"folder={active_project_folder()}")


@pytest.fixture
def projects_dir(tmp_path, monkeypatch):
    for name in ("alpha", "beta", "gamma"):
        (tmp_path / name).mkdir()
        (tmp_path / name / "project.json").write_text("{}", encoding="utf-8")
    (tmp_path / "no_project_json").mkdir()
    monkeypatch.setattr(ui_state, "PROJECTS_DIR", tmp_path)
    return tmp_path


def _run(query: str | None = None) -> AppTest:
    at = AppTest.from_function(_show_active_project)
    if query is not None:
        at.query_params["project"] = query
    return at.run()


def _text(at: AppTest) -> str:
    return " ".join(m.value for m in at.markdown)


def test_new_session_restores_project_from_url(projects_dir):
    at = _run("beta")

    assert not at.exception
    assert "name=beta" in _text(at)


def test_new_session_without_url_has_no_active_project(projects_dir):
    at = _run()

    assert not at.exception
    assert "name=" in _text(at) and "name=beta" not in _text(at)
    assert "project" not in at.query_params


@pytest.mark.parametrize("bad", [
    "../etc", "..", ".", "alpha/../beta", "alpha\\..\\beta", "missing_project",
    "no_project_json", "C:", "", "/abs/path",
])
def test_untrusted_url_values_are_ignored(projects_dir, bad):
    at = _run(bad)

    assert not at.exception
    assert "name=" in _text(at)
    for name in ("alpha", "beta", "gamma"):
        assert f"name={name}" not in _text(at)


def test_session_choice_wins_over_url_and_updates_it(projects_dir):
    at = _run("alpha")
    assert "name=alpha" in _text(at)

    at.session_state["ui_state"].project_folder = str(projects_dir / "gamma")
    at.query_params["project"] = "alpha"
    at.run()

    assert "name=gamma" in _text(at)
    assert at.query_params["project"] == ["gamma"] or at.query_params["project"] == "gamma"


def test_selecting_project_writes_it_to_url(projects_dir):
    def pick() -> None:
        import streamlit as st
        from dashboard.ui.state import set_active_project_folder_name

        set_active_project_folder_name("beta")
        st.write("done")

    at = AppTest.from_function(pick).run()

    assert not at.exception
    assert at.query_params["project"] in ("beta", ["beta"])
