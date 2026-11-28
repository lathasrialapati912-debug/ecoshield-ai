from utils.helpers import timestamp_text


def test_timestamp_text_is_readable():
    timestamp = timestamp_text()
    assert len(timestamp) > 10
    assert "," in timestamp
