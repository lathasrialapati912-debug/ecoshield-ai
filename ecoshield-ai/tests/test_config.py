from types import SimpleNamespace

import config


def test_get_setting_reads_streamlit_secret(monkeypatch):
    monkeypatch.setattr(
        config,
        "st",
        SimpleNamespace(secrets={"GEMINI_API_KEY": " streamlit-key "}),
    )
    monkeypatch.setenv("GEMINI_API_KEY", "environment-key")

    assert config.get_setting("GEMINI_API_KEY") == "streamlit-key"


def test_get_setting_falls_back_to_environment(monkeypatch):
    monkeypatch.setattr(
        config,
        "st",
        SimpleNamespace(secrets={"OTHER_SETTING": "value"}),
    )
    monkeypatch.setenv("GEMINI_API_KEY", " environment-key ")

    assert config.get_setting("GEMINI_API_KEY") == "environment-key"


def test_get_setting_returns_empty_when_unconfigured(monkeypatch):
    monkeypatch.setattr(config, "st", None)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    assert config.get_setting("GEMINI_API_KEY") == ""
