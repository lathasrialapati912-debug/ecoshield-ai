import pytest

from utils.validators import clean_text, validate_aqi


def test_validate_aqi():
    assert validate_aqi("150") == 150


@pytest.mark.parametrize("value", [-1, 501, "abc", None, "", 1.5])
def test_validate_aqi_invalid(value):
    with pytest.raises(ValueError):
        validate_aqi(value)


def test_clean_text():
    assert clean_text("  Delhi \n") == "Delhi"


def test_clean_text_control_characters():
    assert clean_text("A\x00B") == "AB"


def test_clean_text_too_long():
    with pytest.raises(ValueError):
        clean_text("x" * 501)


def test_clean_text_empty_is_allowed_for_optional_fields():
    assert clean_text("  ") == ""


@pytest.mark.parametrize("max_length", [0, -1, 1.5, True])
def test_clean_text_rejects_invalid_max_length(max_length):
    with pytest.raises(ValueError):
        clean_text("text", max_length)
