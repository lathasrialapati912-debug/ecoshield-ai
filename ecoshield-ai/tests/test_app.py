"""Streamlit interaction smoke test for the primary user journeys."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

import config
from database.db_manager import get_community_stats

APP_PATH = Path(__file__).resolve().parents[1] / "app.py"


def _navigate(app: AppTest, page_name: str) -> AppTest:
    app.radio[0].set_value(page_name)
    app.run(timeout=20)
    assert not app.exception
    return app


def _button(app: AppTest, key: str):
    return next(button for button in app.button if button.key == key)


def test_primary_pages_and_actions_work(tmp_path, monkeypatch):
    database_path = tmp_path / "ui-test.db"
    monkeypatch.setenv("ECOSHIELD_DATABASE_PATH", str(database_path))
    monkeypatch.setenv("GEMINI_API_KEY", "")
    monkeypatch.setattr(config, "DATABASE_PATH", database_path)
    monkeypatch.setattr(config, "GEMINI_API_KEY", "")
    app = AppTest.from_file(str(APP_PATH)).run(timeout=20)
    assert not app.exception

    next(widget for widget in app.number_input if widget.key == "aqi_input").set_value(165)
    next(widget for widget in app.text_input if widget.key == "aqi_source_input").set_value(
        "Local notice"
    )
    app.run(timeout=20)
    _button(app, "save_home_aqi").click().run(timeout=20)
    assert app.session_state["aqi"] == 165
    assert app.session_state["aqi_source"] == "Local notice"
    assert len(app.session_state["aqi_history"]) == 1
    assert app.session_state["aqi_history"][0]["AQI"] == 165

    app = _navigate(app, "🌫️ Air Quality")
    next(widget for widget in app.number_input if widget.key == "aqi_input").set_value(205)
    app.run(timeout=20)
    _button(app, "save_dashboard_aqi").click().run(timeout=20)
    assert app.session_state["aqi"] == 205

    app = _navigate(app, "💬 Ask EcoShield")
    _button(app, "example_question_0").click().run(timeout=20)
    assert len(app.session_state["chat_history"]) == 2
    assert app.session_state["chat_history"][0][0] == "You"
    assert app.session_state["chat_history"][1][0] == "EcoShield AI"
    _button(app, "clear_conversation").click().run(timeout=20)
    assert app.session_state["chat_history"] == []
    app.chat_input[0].set_value("How can I reduce indoor pollution?").run(timeout=20)
    assert len(app.session_state["chat_history"]) == 2

    app = _navigate(app, "🗓️ Daily Routine")
    next(widget for widget in app.text_input if widget.key == "routine_location").set_value("Delhi")
    next(widget for widget in app.text_input if widget.key == "routine_occupation").set_value(
        "Teacher"
    )
    app.form_submit_button[0].click().run(timeout=20)
    assert len(app.session_state["routine"]) == 6

    app = _navigate(app, "🏡 Clean-air Home")
    assert any("Keep windows closed" in item.value for item in app.markdown)

    app = _navigate(app, "🌱 Greener Choices")
    app.multiselect[0].select("Private vehicle").run(timeout=20)
    assert any("Public transport or carpool" in item.value for item in app.markdown)

    app = _navigate(app, "📊 My Impact")
    app.form_submit_button[0].click().run(timeout=20)
    assert app.session_state["impact_result"]["co2_avoided_kg"] > 0
    _button(app, "record_impact").click().run(timeout=20)
    assert app.session_state["impact_recorded"] is True

    app = _navigate(app, "👥 Community")
    app.form_submit_button[0].click().run(timeout=20)
    assert app.session_state["aqi"] == 205
    assert any("added to the anonymous total" in item.value for item in app.success)
    assert get_community_stats(database_path)["total_actions"] == 2
