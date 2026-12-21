"""Vercel serverless entry point for the Calc-Desk FastAPI application."""
from pathlib import Path
import sys

# Ensure imports work consistently in Vercel's function build environment.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.main import app  # noqa: E402

__all__ = ["app"]
