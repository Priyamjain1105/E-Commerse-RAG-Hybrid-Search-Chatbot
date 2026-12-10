"""Simple Flask web server for the LangChain agentic chatbot."""

from __future__ import annotations

import os
from pathlib import Path
import sys

from flask import Flask, jsonify, render_template, request

_BASE_DIR = Path(__file__).resolve().parent
if str(_BASE_DIR) not in sys.path:
    sys.path.insert(0, str(_BASE_DIR))

from agent import ask_agent  # noqa: E402

app = Flask(__name__, template_folder=str(_BASE_DIR / "templates"))


@app.get("/")
def index():
    """Serve the simple chat interface."""
    return render_template("index.html")


@app.get("/health")
def health():
    """Basic health check endpoint."""
    return jsonify({"status": "ok"})


@app.post("/chat")
def chat():
    """Accept a user message and return the agent's response."""
    payload = request.get_json(silent=True) or {}
    user_message = payload.get("message", "")
    if not isinstance(user_message, str) or not user_message.strip():
        return jsonify({"error": "Please provide a non-empty 'message'."}), 400

    try:
        reply = ask_agent(user_message)
        return jsonify({"reply": reply})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    app.run(host="127.0.0.1", port=port, debug=True)
