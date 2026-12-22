"""Entrypoint for running the app locally and on Vercel."""

import os
from pathlib import Path
import sys
from urllib.parse import parse_qs, urlencode

# Ensure this folder is importable when Vercel loads run.py
BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from app import app  # noqa: E402


class VercelPathMiddleware:
    """Restore the original URL path when Vercel routes requests to /run.py."""

    def __init__(self, wsgi_app):
        self.wsgi_app = wsgi_app

    def __call__(self, environ, start_response):
        params = parse_qs(environ.get("QUERY_STRING", ""), keep_blank_values=True)
        if "__path" in params:
            raw_path = params.pop("__path")[0]
            environ["PATH_INFO"] = raw_path if raw_path.startswith("/") else f"/{raw_path}"
            environ["QUERY_STRING"] = urlencode(params, doseq=True)
        elif environ.get("PATH_INFO") == "/run.py":
            environ["PATH_INFO"] = "/"
        return self.wsgi_app(environ, start_response)


app.wsgi_app = VercelPathMiddleware(app.wsgi_app)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.getenv("PORT", "5000")), debug=True)
