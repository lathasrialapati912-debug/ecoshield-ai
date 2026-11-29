"""Application configuration."""

import os
from dataclasses import dataclass
from pathlib import Path

try:
    import streamlit as st
    from streamlit.errors import StreamlitSecretNotFoundError
except ImportError:
    st = None
    StreamlitSecretNotFoundError = RuntimeError

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


@dataclass(frozen=True)
class AppSettings:
    """Immutable application settings loaded from environment and secrets."""

    gemini_api_key: str
    gemini_model: str
    database_path: Path


def get_setting(name: str) -> str:
    """Return a setting from Streamlit secrets or the environment."""
    if st is not None:
        try:
            value = st.secrets.get(name, "")
            if value:
                return str(value).strip()
        except StreamlitSecretNotFoundError:
            pass
    return os.getenv(name, "").strip()


GEMINI_API_KEY = get_setting("GEMINI_API_KEY")
GEMINI_MODEL = get_setting("GEMINI_MODEL") or "gemini-3.8-flash"
DATABASE_PATH = Path(os.getenv("ECOSHIELD_DATABASE_PATH", BASE_DIR / "ecoshield.db"))
SETTINGS = AppSettings(
    gemini_api_key=GEMINI_API_KEY,
    gemini_model=GEMINI_MODEL,
    database_path=DATABASE_PATH,
)
