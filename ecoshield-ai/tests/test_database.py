import math

import pytest

from database.db_manager import (
    get_community_stats,
    initialize_database,
    record_action,
    register_household,
)


def test_database_insert_and_retrieval(tmp_path):
    database = tmp_path / "test.db"
    initialize_database(database)

    assert register_household(database, "anonymous-test-id")
    assert not register_household(database, "anonymous-test-id")
    action_id = record_action(database, "Cycle instead of car", "Transport", 2.5)

    assert action_id > 0
    stats = get_community_stats(database)
    assert stats["total_actions"] == 1
    assert stats["households"] == 1
    assert stats["estimated_co2_kg"] == 2.5
    assert stats["popular"][0]["action_name"] == "Cycle instead of car"


def test_database_empty(tmp_path):
    database = tmp_path / "empty.db"
    initialize_database(database)
    stats = get_community_stats(database)
    assert stats["total_actions"] == 0
    assert stats["households"] == 0
    assert stats["popular"] == []


@pytest.mark.parametrize("amount", [-1, math.nan, math.inf, -math.inf, "unknown", True])
def test_database_rejects_invalid_estimates(tmp_path, amount):
    database = tmp_path / "invalid.db"
    initialize_database(database)
    with pytest.raises(ValueError):
        record_action(database, "Action", "Category", amount)


def test_database_bounds_text_fields(tmp_path):
    database = tmp_path / "bounded.db"
    initialize_database(database)
    with pytest.raises(ValueError):
        record_action(database, "x" * 121, "Category", 0)


def test_database_keeps_sql_like_input_as_data(tmp_path):
    database = tmp_path / "parameterized.db"
    initialize_database(database)
    record_action(database, "'); DROP TABLE actions; --", "Test", 0)
    assert get_community_stats(database)["total_actions"] == 1


def test_database_rejects_unreasonable_estimate(tmp_path):
    database = tmp_path / "large-estimate.db"
    initialize_database(database)
    with pytest.raises(ValueError):
        record_action(database, "Action", "Test", 1_000_001)
