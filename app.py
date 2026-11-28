"""Workspace-root launcher for the EcoShield AI Streamlit application."""

import runpy
import sys
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parent / "ecoshield-ai"
PROJECT_APP = PROJECT_DIR / "app.py"

if not PROJECT_APP.is_file():
    raise FileNotFoundError(
        f"EcoShield app not found at {PROJECT_APP}. "
        "Make sure the ecoshield-ai folder is beside this launcher."
    )

sys.path.insert(0, str(PROJECT_DIR))
runpy.run_path(str(PROJECT_APP), run_name="__main__")
