"""Indoor air quality recommendations."""

from typing import TypedDict


class IndoorRecommendation(TypedDict):
    action: str
    reason: str
    benefit: str
    impact: str
    limitation: str


def indoor_recommendations(outdoor_aqi: int, conditions: list[str]) -> list[IndoorRecommendation]:
    """Return recommendations tailored to outdoor AQI and household conditions."""
    if (
        not isinstance(outdoor_aqi, int)
        or isinstance(outdoor_aqi, bool)
        or not 0 <= outdoor_aqi <= 500
    ):
        raise ValueError("Outdoor AQI must be between 0 and 500.")
    high_outdoor = outdoor_aqi >= 151
    recommendations = []
    if high_outdoor:
        recommendations.append(
            {
                "action": (
                    "Keep windows closed unless a local air-quality source "
                    "confirms outdoor air is cleaner."
                ),
                "reason": "Opening windows can bring high outdoor PM2.5 indoors.",
                "benefit": "Helps preserve cleaner indoor air.",
            }
        )
    else:
        recommendations.append(
            {
                "action": (
                    "Ventilate briefly during cooler, lower-AQI periods if indoor air feels stale."
                ),
                "reason": (
                    "Short ventilation can reduce trapped indoor pollutants "
                    "when outdoor air is suitable."
                ),
                "benefit": "Improves fresh-air exchange without prolonged pollution exposure.",
            }
        )
    recommendations.extend(
        [
            {
                "action": "Avoid incense, candles, smoking, and unnecessary combustion.",
                "reason": "Combustion directly adds particles and gases indoors.",
                "benefit": "Immediate indoor air-quality improvement.",
            },
            {
                "action": "Use kitchen exhaust outside and clean the filter regularly.",
                "reason": "Cooking is a major source of indoor particles.",
                "benefit": "Reduces particles and odours.",
            },
            {
                "action": (
                    "Dust with a damp cloth and vacuum with a sealed "
                    "HEPA-filter vacuum where available."
                ),
                "reason": "Dry dusting may redistribute particles.",
                "benefit": "Lower settled dust and resuspension.",
            },
        ]
    )
    if "HEPA purifier" in conditions:
        recommendations.append(
            {
                "action": (
                    "Use a correctly sized HEPA purifier in the occupied room "
                    "and replace filters on schedule."
                ),
                "reason": "CADR and room size determine effectiveness.",
                "benefit": "Can reduce airborne particles indoors.",
            }
        )
    if "Children" in conditions:
        recommendations.append(
            {
                "action": (
                    "Place cleaner-air measures in the children's primary sleeping and study area."
                ),
                "reason": "Children breathe more relative to body size and need protected indoor time.",
                "benefit": "Creates a lower-exposure rest area.",
            }
        )
    if "Elderly or sensitive people" in conditions:
        recommendations.append(
            {
                "action": (
                    "Create a clearly identified cleaner-air room and check "
                    "local public-health advice."
                ),
                "reason": (
                    "Sensitive household members may benefit from continuous lower-exposure areas."
                ),
                "benefit": "Concentrates limited filtration or ventilation resources.",
            }
        )
    for recommendation in recommendations:
        recommendation.setdefault(
            "impact",
            "Potential reduction in personal indoor exposure; not an ambient-air measurement.",
        )
        recommendation.setdefault(
            "limitation",
            "Effect varies with room size, outdoor conditions, sealing, and filter or ventilation use.",
        )
    return recommendations
