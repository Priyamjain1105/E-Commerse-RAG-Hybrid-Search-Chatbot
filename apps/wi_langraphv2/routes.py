"""HTTP routes for Next Candidate."""
from __future__ import annotations

from flask import Flask, jsonify, render_template, request

from agent import analyze_job_role


def register_routes(app: Flask) -> None:
    """Attach all HTTP routes to the Flask app."""

    @app.get("/")
    def index():
        """Serve the Next Candidate UI."""
        return render_template("index.html")

    @app.post("/api/analyze-role")
    def analyze_role():
        """Analyze a job role using the LangChain agent module."""
        payload = request.get_json(silent=True) or {}
        role = (payload.get("role") or "").strip()

        if not role:
            return jsonify({"error": "Job role is required."}), 400

        try:
            brief = analyze_job_role(role)
            #return jsonify({"role": role, **brief.model_dump()})  # was in langchain version
            return jsonify(brief)
        except Exception as exc:
            return jsonify({"error": str(exc)}), 500
