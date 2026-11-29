from unittest.mock import patch

import pytest

from modules.ai_assistant import GeminiAssistant, fallback_answer


def test_missing_api_key_fallback():
    answer = GeminiAssistant("").ask("How can I reduce indoor pollution?")
    assert "HEPA" in answer or "indoor" in answer.lower()


def test_empty_question():
    with pytest.raises(ValueError):
        GeminiAssistant("").ask(" ")


def test_fallback_exercise_answer():
    answer = fallback_answer("Is outdoor exercise safe today?")
    assert "AQI" in answer


@patch("google.genai.Client")
def test_ai_api_error_uses_fallback(mock_client):
    mock_client.return_value.models.generate_content.side_effect = RuntimeError("API unavailable")
    answer = GeminiAssistant("test-key").ask("How can I protect my family?")
    assert "offline guidance" in answer.lower()
    assert "smog" in answer.lower() or "AQI" in answer


@patch("google.genai.Client")
def test_ai_success_returns_model_text(mock_client):
    mock_client.return_value.models.generate_content.return_value.text = (
        "Check the local AQI before outdoor activity."
    )
    answer = GeminiAssistant("test-key", timeout=7).ask(
        "Can I exercise?", "Delhi", "Outdoor worker"
    )
    assert answer == "Check the local AQI before outdoor activity."
    request = mock_client.return_value.models.generate_content.call_args.kwargs
    assert request["model"] == "gemini-3.8-flash"
    assert request["config"].http_options.timeout == 7000


@patch("google.genai.Client")
def test_blank_ai_response_uses_labeled_offline_answer(mock_client):
    mock_client.return_value.models.generate_content.return_value.text = ""
    answer = GeminiAssistant("test-key").ask("What should I do?")
    assert "offline guidance" in answer.lower()


@pytest.mark.parametrize("timeout", [0, 61, 1.5, True])
def test_ai_rejects_invalid_timeout(timeout):
    with pytest.raises(ValueError):
        GeminiAssistant("test-key", timeout=timeout)


@patch("google.genai.Client")
def test_malformed_ai_response_text_is_safe(mock_client):
    mock_client.return_value.models.generate_content.return_value.text = 42
    answer = GeminiAssistant("test-key").ask("What should I do?")
    assert "offline guidance" in answer.lower()
