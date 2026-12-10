"""Application entrypoint for local runs and Vercel deployment."""

from __future__ import annotations

import os
from pathlib import Path
import sys
from urllib.parse import parse_qs, urlencode

_BASE_DIR = Path(__file__).resolve().parent
if str(_BASE_DIR) not in sys.path:
    sys.path.insert(0, str(_BASE_DIR))

from app import app  # noqa: E402


class _VercelPathMiddleware:
    """Restore original PATH_INFO when Vercel routes requests to /run.py."""

    def __init__(self, wsgi_app):
        self.wsgi_app = wsgi_app

    def __call__(self, environ, start_response):
        query_string = environ.get("QUERY_STRING", "")
        if "__path=" in query_string:
            params = parse_qs(query_string, keep_blank_values=True)
            if "__path" in params:
                raw_path = params.pop("__path")[0]
                environ["PATH_INFO"] = (
                    raw_path if raw_path.startswith("/") else f"/{raw_path}"
                )
                environ["QUERY_STRING"] = urlencode(params, doseq=True)
        elif environ.get("PATH_INFO") == "/run.py":
            environ["PATH_INFO"] = "/"
        return self.wsgi_app(environ, start_response)


app.wsgi_app = _VercelPathMiddleware(app.wsgi_app)

if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    app.run(host="127.0.0.1", port=port, debug=True)
