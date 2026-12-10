"""Vercel serverless entrypoint exposing the Flask WSGI app."""

from __future__ import annotations

from pathlib import Path
import sys

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from app import app  # noqa: E402,F401

