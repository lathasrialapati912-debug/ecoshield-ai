"""Transparent estimated impact calculations."""

import math
from typing import TypedDict

PETROL_KG_CO2_PER_KM = 0.192
GRID_KG_CO2_PER_KWH = 0.82
SUSTAINABLE_ACTION_KG_CO2 = 0.5


class ImpactResult(TypedDict):
    co2_avoided_kg: float
    vehicle_trips_avoided: float
    sustainable_actions: float
    energy_savings_kwh: float


def calculate_impact(
    distance_km: float,
    trips_avoided: int,
    sustainable_actions: int,
    energy_kwh_saved: float,
    weeks: int = 1,
) -> ImpactResult:
    """Calculate clearly labeled emission estimates, not measured AQI improvement."""
    if any(
        isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value)
        for value in (distance_km, energy_kwh_saved)
    ):
        raise ValueError("Distance and energy values must be finite numbers.")
    if any(
        isinstance(value, bool) or not isinstance(value, int)
        for value in (trips_avoided, sustainable_actions, weeks)
    ):
        raise ValueError("Trips, actions, and weeks must be whole numbers.")
    if distance_km < 0 or trips_avoided < 0 or sustainable_actions < 0:
        raise ValueError("Values cannot be negative.")
    if energy_kwh_saved < 0:
        raise ValueError("Energy saved cannot be negative.")
    if weeks < 1:
        raise ValueError("Weeks must be at least 1.")

    avoided_trips_co2 = trips_avoided * distance_km * PETROL_KG_CO2_PER_KM
    action_co2 = sustainable_actions * SUSTAINABLE_ACTION_KG_CO2
    energy_co2 = energy_kwh_saved * GRID_KG_CO2_PER_KWH
    weekly_co2 = avoided_trips_co2 + action_co2 + energy_co2
    return {
        "co2_avoided_kg": round(weekly_co2 * weeks, 2),
        "vehicle_trips_avoided": float(trips_avoided * weeks),
        "sustainable_actions": float(sustainable_actions * weeks),
        "energy_savings_kwh": round(energy_kwh_saved * weeks, 2),
    }
