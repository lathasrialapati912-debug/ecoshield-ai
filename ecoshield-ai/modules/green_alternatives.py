"""Sustainable alternative recommendations."""

from functools import lru_cache
from typing import TypedDict


class GreenAlternative(TypedDict):
    current: str
    alternative: str
    benefit: str
    limitation: str
    impact: str


@lru_cache(maxsize=256)
def _find_green_alternatives(
    choices: tuple[str, ...],
) -> tuple[GreenAlternative, ...]:
    alternatives = {
        "Private vehicle": {
            "alternative": "Public transport or carpool",
            "benefit": "May avoid duplicate trips and reduce fuel use.",
            "limitation": "Public transport and shared rides may not always be available.",
            "impact": "Can reduce transport emissions when it replaces private-vehicle trips.",
        },
        "Short car trips": {
            "alternative": "Walking or cycling when safe",
            "benefit": "Avoids direct trip emissions and supports activity.",
            "limitation": "Use only when traffic and AQI are safe.",
            "impact": "Zero direct trip fuel use for a safe, replaced short trip.",
        },
        "Old inefficient appliance": {
            "alternative": "Repair or replace with an efficient model",
            "benefit": "Can reduce electricity use over the appliance's lifetime.",
            "limitation": "Replacement has a manufacturing footprint and upfront cost.",
            "impact": "Potential lifetime electricity savings; verify regional appliance ratings.",
        },
        "Disposable items": {
            "alternative": "Durable reusable item",
            "benefit": "Reduces repeated material use and waste.",
            "limitation": "Choose reuse only if cleaning is practical.",
            "impact": "Reduces waste only when the reusable item replaces multiple disposables.",
        },
        "Incense or candle use": {
            "alternative": "Natural ventilation or fragrance-free alternatives",
            "benefit": "Avoids direct indoor particle and combustion emissions.",
            "limitation": "Ventilate only when outdoor air is suitable.",
            "impact": "Potential personal indoor-pollution reduction, not ambient-air improvement.",
        },
    }
    return tuple(
        {"current": choice, **alternatives[choice]} for choice in choices if choice in alternatives
    )


def find_green_alternatives(choices: list[str]) -> list[GreenAlternative]:
    """Return alternatives as a defensive list of dictionaries."""
    if not isinstance(choices, list):
        raise ValueError("Choices must be a list.")
    return [dict(item) for item in _find_green_alternatives(tuple(choices))]
