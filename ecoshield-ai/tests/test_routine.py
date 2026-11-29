import pytest

from modules.routine_planner import generate_daily_routine


def test_routine_generation():
    routine = generate_daily_routine(
        "Delhi",
        "Teacher",
        "Public transport",
        45,
        4,
        "Family",
        "Low",
        200,
    )
    periods = [item["period"] for item in routine]
    assert periods == ["Morning", "Travel", "Work or college", "Afternoon", "Evening", "Night"]
    assert all(item["action"] for item in routine)


@pytest.mark.parametrize(
    ("location", "occupation", "transport", "outdoor", "household"),
    [
        ("", "Teacher", "Walking", 30, 2),
        ("Delhi", "", "Walking", 30, 2),
        ("Delhi", "Teacher", "", 30, 2),
        ("Delhi", "Teacher", "Walking", -1, 2),
        ("Delhi", "Teacher", "Walking", 30, 21),
    ],
)
def test_invalid_routine(location, occupation, transport, outdoor, household):
    with pytest.raises(ValueError):
        generate_daily_routine(location, occupation, transport, outdoor, household, "Family", "Low")


def test_routine_rejects_invalid_aqi():
    with pytest.raises(ValueError):
        generate_daily_routine("Delhi", "Teacher", "Walking", 30, 2, "Family", "Low", aqi=501)


def test_routine_rejects_fractional_minutes():
    with pytest.raises(ValueError):
        generate_daily_routine("Delhi", "Teacher", "Walking", 30.5, 2, "Family", "Low")


def test_routine_uses_location_occupation_family_budget_and_outdoor_duration():
    routine = generate_daily_routine(
        "Delhi",
        "Pregnancy support worker",
        "Public transport",
        30,
        5,
        "Children and older adults",
        "Low",
        200,
    )
    morning = routine[0]["action"]
    evening = routine[4]["action"]
    afternoon = routine[3]["action"]

    assert "Delhi" in morning
    assert "Pregnancy support worker" in morning
    assert "household of 5" in evening
    assert "Children and older adults" in evening
    assert "low-cost" in afternoon
    assert "30 minutes" in afternoon
