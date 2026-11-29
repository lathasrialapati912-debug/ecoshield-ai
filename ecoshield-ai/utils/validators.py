"""Input validation helpers."""

import re


def clean_text(value: str, max_length: int = 500) -> str:
    """Trim text, reject control characters, and enforce a length limit."""
    if not isinstance(value, str):
        raise ValueError("Input must be text.")
    if isinstance(max_length, bool) or not isinstance(max_length, int) or max_length < 1:
        raise ValueError("Maximum length must be a positive whole number.")
    cleaned = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", value).strip()
    if len(cleaned) > max_length:
        raise ValueError(f"Input must be {max_length} characters or fewer.")
    return cleaned


def validate_aqi(value: object) -> int:
    """Validate and return an AQI integer."""
    if isinstance(value, bool):
        raise ValueError("AQI must be a whole number.")
    if isinstance(value, float) and not value.is_integer():
        raise ValueError("AQI must be a whole number.")
    try:
        aqi = int(value)
    except (TypeError, ValueError) as exc:
        raise ValueError("AQI must be a whole number.") from exc
    if not 0 <= aqi <= 500:
        raise ValueError("AQI must be between 0 and 500.")
    return aqi
