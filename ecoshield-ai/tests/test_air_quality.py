import pytest

from modules.air_quality import classify_aqi


@pytest.mark.parametrize(
    ("aqi", "category"),
    [
        (0, "Good"),
        (50, "Good"),
        (51, "Moderate"),
        (100, "Moderate"),
        (101, "Unhealthy for Sensitive Groups"),
        (150, "Unhealthy for Sensitive Groups"),
        (151, "Unhealthy"),
        (200, "Unhealthy"),
        (201, "Very Unhealthy"),
        (300, "Very Unhealthy"),
        (301, "Hazardous"),
        (500, "Hazardous"),
    ],
)
def test_aqi_boundaries(aqi, category):
    assert classify_aqi(aqi).category == category


@pytest.mark.parametrize("aqi", [-1, 501, 1000])
def test_invalid_aqi_range(aqi):
    with pytest.raises(ValueError):
        classify_aqi(aqi)


@pytest.mark.parametrize("aqi", [None, "100", 100.5, True])
def test_invalid_aqi_type(aqi):
    with pytest.raises(ValueError):
        classify_aqi(aqi)
