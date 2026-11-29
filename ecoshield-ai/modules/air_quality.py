"""AQI classification and health guidance."""

from dataclasses import dataclass
from functools import lru_cache


@dataclass(frozen=True)
class AqiResult:
    category: str
    color: str
    text_color: str
    guidance: str


@lru_cache(maxsize=501)
def classify_aqi(aqi: int) -> AqiResult:
    """Classify AQI using the US EPA AQI 0-500 scale."""
    if not isinstance(aqi, int) or isinstance(aqi, bool):
        raise ValueError("AQI must be an integer.")
    if not 0 <= aqi <= 500:
        raise ValueError("AQI must be between 0 and 500.")
    if aqi <= 50:
        return AqiResult("Good", "#2E7D32", "#0B3D2E",
                          "Enjoy outdoor activity; keep normal healthy routines.")
    if aqi <= 100:
        return AqiResult(
            "Moderate",
            "#F9A825",
            "#4A3700",
            "Most people can be active outdoors. "
            "Sensitive people should watch for symptoms.",
        )
    if aqi <= 150:
        return AqiResult("Unhealthy for Sensitive Groups", "#EF6C00", "#4A2600",
                          "Sensitive groups should reduce prolonged or intense outdoor activity.")
    if aqi <= 200:
        return AqiResult(
            "Unhealthy",
            "#C62828",
            "#FFFFFF",
            "Reduce outdoor exertion and keep windows closed "
            "if indoor air is cleaner.",
        )
    if aqi <= 300:
        return AqiResult(
            "Very Unhealthy",
            "#6A1B9A",
            "#FFFFFF",
            "Avoid outdoor exercise and consider an appropriate "
            "HEPA purifier indoors.",
        )
    return AqiResult(
        "Hazardous",
        "#7E0C1C",
        "#FFFFFF",
        "Stay indoors, limit outdoor exposure, and follow "
        "local public-health guidance.",
    )
