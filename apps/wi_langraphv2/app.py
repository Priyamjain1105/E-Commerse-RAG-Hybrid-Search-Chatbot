"""Flask application entry point for Next Candidate."""
from __future__ import annotations

import sys
from pathlib import Path

from flask import Flask

from routes import register_routes

_BASE_DIR = Path(__file__).resolve().parent
if str(_BASE_DIR) not in sys.path:
    sys.path.insert(0, str(_BASE_DIR))

app = Flask(__name__, template_folder=str(_BASE_DIR / "templates"))
register_routes(app)

if __name__ == "__main__":
    app.run(debug=True)
