"""Sustainable alternative recommendations."""

from functools import lru_cache
from typing import Dict, List


@lru_cache(maxsize=256)
def _find_green_alternatives(choices: tuple[str, ...]) -> tuple[Dict[str, str], ...]:
    alternatives = {
        "Private vehicle": {
            "alternative": "Public transport or carpool",
            "benefit": "May avoid duplicate trips and reduce fuel use.",
            "limitation": "Public transport and shared rides may not always be available.",
        },
        "Short car trips": {
            "alternative": "Walking or cycling when safe",
            "benefit": "Avoids direct trip emissions and supports activity.",
            "limitation": "Use only when traffic and AQI are safe.",
        },
        "Old inefficient appliance": {
            "alternative": "Repair or replace with an efficient model",
            "benefit": "Can reduce electricity use over the appliance's lifetime.",
            "limitation": "Replacement has a manufacturing footprint and upfront cost.",
        },
        "Disposable items": {
            "alternative": "Durable reusable item",
            "benefit": "Reduces repeated material use and waste.",
            "limitation": "Choose reuse only if cleaning is practical.",
        },
        "Incense or candle use": {
            "alternative": "Natural ventilation or fragrance-free alternatives",
            "benefit": "Avoids direct indoor particle and combustion emissions.",
            "limitation": "Ventilate only when outdoor air is suitable.",
        },
    }
    return tuple(
        {"current": choice, **alternatives[choice]}
        for choice in choices
        if choice in alternatives
    )


def find_green_alternatives(choices: List[str]) -> List[Dict[str, str]]:
    """Return alternatives as a defensive list of dictionaries."""
    if not isinstance(choices, list):
        raise ValueError("Choices must be a list.")
    return [dict(item) for item in _find_green_alternatives(tuple(choices))]
