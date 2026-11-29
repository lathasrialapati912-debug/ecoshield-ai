import pytest

from modules.indoor_air import indoor_recommendations


def test_high_outdoor_aqi_advises_against_open_windows():
    tips = indoor_recommendations(151, [])
    assert "Keep windows closed" in tips[0]["action"]


def test_lower_outdoor_aqi_allows_brief_ventilation():
    tips = indoor_recommendations(50, [])
    assert "Ventilate briefly" in tips[0]["action"]


@pytest.mark.parametrize("aqi", [-1, 501, 20.5, True])
def test_indoor_rejects_invalid_aqi(aqi):
    with pytest.raises(ValueError):
        indoor_recommendations(aqi, [])


def test_indoor_recommendations_cover_household_conditions():
    tips = indoor_recommendations(100, ["HEPA purifier", "Children", "Elderly or sensitive people"])
    actions = [tip["action"] for tip in tips]
    assert any("HEPA purifier" in action for action in actions)
    assert any("children" in action.lower() for action in actions)
    assert any("cleaner-air room" in action for action in actions)


def test_indoor_recommendations_explain_impact_and_limitations():
    tips = indoor_recommendations(151, ["HEPA purifier"])
    assert all(tip["impact"] for tip in tips)
    assert all(tip["limitation"] for tip in tips)
