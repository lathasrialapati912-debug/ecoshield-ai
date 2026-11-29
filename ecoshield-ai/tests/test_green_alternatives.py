import pytest

from modules.green_alternatives import find_green_alternatives


def test_find_all_supported_alternatives():
    choices = ["Private vehicle", "Short car trips", "Disposable items"]

    suggestions = find_green_alternatives(choices)

    assert len(suggestions) == 3
    assert suggestions[0]["alternative"] == "Public transport or carpool"
    assert suggestions[1]["current"] == "Short car trips"


def test_find_green_alternatives_ignores_unknown_choices():
    assert find_green_alternatives(["Unknown choice"]) == []


def test_find_green_alternatives_defensive_copy():
    choices = ["Private vehicle"]
    suggestions = find_green_alternatives(choices)
    suggestions[0]["alternative"] = "Changed"

    assert find_green_alternatives(choices)[0]["alternative"] == "Public transport or carpool"


def test_find_green_alternatives_rejects_non_list():
    with pytest.raises(ValueError):
        find_green_alternatives(("Private vehicle",))


def test_green_alternatives_include_impact_and_limitation():
    suggestion = find_green_alternatives(["Private vehicle"])[0]
    assert suggestion["impact"]
    assert suggestion["limitation"]
