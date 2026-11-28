"""Presentation and formatting helpers."""

from datetime import datetime


def timestamp_text() -> str:
    """Return a readable local timestamp."""
    return datetime.now().strftime("%d %b %Y, %I:%M %p")
