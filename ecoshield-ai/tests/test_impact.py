import pytest

from modules.impact_calculator import calculate_impact


def test_impact_calculation():
    result = calculate_impact(10, 2, 4, 5, 1)
    assert result["co2_avoided_kg"] == 9.94
    assert result["vehicle_trips_avoided"] == 2
    assert result["sustainable_actions"] == 4
    assert result["energy_savings_kwh"] == 5.0


def test_impact_period():
    result = calculate_impact(1, 1, 1, 1, 4)
    assert result["co2_avoided_kg"] == 6.05
    assert result["vehicle_trips_avoided"] == 4


@pytest.mark.parametrize(
    ("distance", "trips", "actions", "energy", "weeks"),
    [
        (-1, 1, 1, 1, 1),
        (1, -1, 1, 1, 1),
        (1, 1, -1, 1, 1),
        (1, 1, 1, -1, 1),
        (1, 1, 1, 1, 0),
        (float("nan"), 1, 1, 1, 1),
        (float("inf"), 1, 1, 1, 1),
        (1, 1, 1, float("nan"), 1),
        (1, 1.5, 1, 1, 1),
        (1, 1, 1, 1, 1.5),
    ],
)
def test_invalid_impact(distance, trips, actions, energy, weeks):
    with pytest.raises(ValueError):
        calculate_impact(distance, trips, actions, energy, weeks)
