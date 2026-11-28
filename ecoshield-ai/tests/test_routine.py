import pytest

from modules.routine_planner import generate_daily_routine


def test_routine_generation():
    routine = generate_daily_routine(
        "Delhi", "Teacher", "Public transport", 45, 4,
        "Family", "Low", 200,
    )
    periods = [item["period"] for item in routine]
    assert periods == ["Morning", "Travel", "Work or college", "Afternoon", "Evening", "Night"]
    assert all(item["action"] for item in routine)


@pytest.mark.parametrize(
    ("location", "occupation", "transport", "outdoor", "household"),
    [("", "Teacher", "Walking", 30, 2), ("Delhi", "", "Walking", 30, 2),
     ("Delhi", "Teacher", "", 30, 2), ("Delhi", "Teacher", "Walking", -1, 2),
     ("Delhi", "Teacher", "Walking", 30, 21)],
)
def test_invalid_routine(location, occupation, transport, outdoor, household):
    with pytest.raises(ValueError):
        generate_daily_routine(location, occupation, transport, outdoor, household,
                               "Family", "Low")


def test_routine_rejects_invalid_aqi():
    with pytest.raises(ValueError):
        generate_daily_routine(
            "Delhi", "Teacher", "Walking", 30, 2, "Family", "Low", aqi=501
        )


def test_routine_rejects_fractional_minutes():
    with pytest.raises(ValueError):
        generate_daily_routine(
            "Delhi", "Teacher", "Walking", 30.5, 2, "Family", "Low"
        )
