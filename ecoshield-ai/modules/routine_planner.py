"""Personalized daily pollution-aware routine generation."""

from functools import lru_cache
from typing import TypedDict

from utils.validators import clean_text


class RoutineItem(TypedDict):
    period: str
    action: str
    reason: str
    benefit: str
    impact: str
    difficulty: str


@lru_cache(maxsize=256)
def _generate_daily_routine(
    location: str,
    occupation: str,
    transport: str,
    outdoor_minutes: int,
    household_size: int,
    lifestyle: str,
    budget: str,
    aqi: int,
) -> tuple[RoutineItem, ...]:
    """Build the cached immutable routine before exposing mutable copies."""
    high = aqi >= 151
    outdoor = (
        "Move vigorous activity indoors; limit necessary trips."
        if high
        else "Choose a short, lower-effort outdoor activity away from traffic."
    )
    travel = {
        "Private vehicle": "Combine errands and avoid idling.",
        "Public transport": (
            "Use the least crowded route available and keep necessary windows closed."
        ),
        "Walking": "Walk on low-traffic streets; reschedule if AQI is high.",
        "Cycling": "Cycle only on safer-air days and avoid main-road congestion.",
        "Carpool": "Share trips and plan a single route.",
    }.get(transport, "Choose the lowest-emission option that is safe for the conditions.")

    family_scope = (
        "For a household of {}, prioritize a clean sleeping and rest area that considers {}."
    ).format(household_size, lifestyle or "all household members")
    budget_note = (
        "Choose free or low-cost steps first."
        if budget == "Low"
        else "Choose practical steps that fit the selected budget."
    )

    return (
        {
            "period": "Morning",
            "action": (
                f"For {occupation} in {location}, check AQI and prepare a "
                "well-fitted mask for essential winter travel."
            ),
            "reason": "Winter smog and outdoor conditions can change quickly.",
            "benefit": "Reduces exposure during the highest-risk part of the day.",
            "impact": "Low cost; immediate exposure reduction",
            "difficulty": "Easy",
        },
        {
            "period": "Travel",
            "action": travel,
            "reason": "Transport choices affect both personal exposure and emissions.",
            "benefit": "Lower fuel use and roadside exposure.",
            "impact": "Small to moderate weekly emissions reduction",
            "difficulty": "Easy",
        },
        {
            "period": "Work or college",
            "action": (
                outdoor
                if aqi >= 151
                else "Take one low-exertion break; choose an indoor or sheltered area."
            ),
            "reason": "AQI and exertion determine how much pollution is inhaled.",
            "benefit": "Limits personal exposure; keeps routines realistic.",
            "impact": "Direct short-term exposure reduction",
            "difficulty": "Easy",
        },
        {
            "period": "Afternoon",
            "action": (
                f"Limit outdoor time to the current need ({outdoor_minutes} minutes planned). "
                f"{budget_note}"
            ),
            "reason": "Less time outside means less cumulative exposure.",
            "benefit": "Reduces exposure while preserving essential activity.",
            "impact": "Exposure reduction varies with duration",
            "difficulty": "Easy",
        },
        {
            "period": "Evening",
            "action": f"{family_scope} Cook with exhaust ventilation and avoid indoor smoke.",
            "reason": "Indoor combustion can add PM2.5 and other pollutants.",
            "benefit": "Cleaner indoor air and lower household emissions.",
            "impact": "Immediate indoor benefit",
            "difficulty": "Easy",
        },
        {
            "period": "Night",
            "action": "Run an appropriately sized HEPA purifier and maintain its filter.",
            "reason": "A cleaner bedroom reduces overnight exposure.",
            "benefit": "Lower indoor particle levels where data is available.",
            "impact": "Possible indoor PM2.5 reduction",
            "difficulty": "Easy",
        },
    )


def generate_daily_routine(
    location: str,
    occupation: str,
    transport: str,
    outdoor_minutes: int,
    household_size: int,
    lifestyle: str,
    budget: str,
    aqi: int = 100,
) -> list[RoutineItem]:
    """Generate a structured, practical routine."""
    location = clean_text(location, 100)
    occupation = clean_text(occupation, 100)
    transport = clean_text(transport, 50)
    lifestyle = clean_text(lifestyle, 300)
    budget = clean_text(budget, 30)
    if not location or not occupation or not transport:
        raise ValueError("Location, occupation, and transportation are required.")
    if (
        not isinstance(outdoor_minutes, int)
        or isinstance(outdoor_minutes, bool)
        or not 0 <= outdoor_minutes <= 480
    ):
        raise ValueError("Outdoor duration must be between 0 and 480 minutes.")
    if (
        not isinstance(household_size, int)
        or isinstance(household_size, bool)
        or not 1 <= household_size <= 20
    ):
        raise ValueError("Household size must be between 1 and 20.")
    if not isinstance(aqi, int) or isinstance(aqi, bool) or not 0 <= aqi <= 500:
        raise ValueError("AQI must be a whole number between 0 and 500.")
    routine = _generate_daily_routine(
        location,
        occupation,
        transport,
        outdoor_minutes,
        household_size,
        lifestyle,
        budget,
        aqi,
    )
    return [dict(item) for item in routine]
