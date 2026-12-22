"""Simple Flask + LangChain agentic chatbot using Google Gemini."""

import ast
import operator
import os
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv 
from flask import Flask, jsonify, render_template, request
from langchain.agents import create_agent

BASE_DIR = Path(__file__).resolve().parent

# Load variables from root .env or local .env (if present)
for env_file in (BASE_DIR.parent / ".env", BASE_DIR / ".env"):
    if env_file.exists():
        load_dotenv(env_file, override=True)

app = Flask(__name__, template_folder=str(BASE_DIR / "templates"))

# Supported math operators for the calculator tool
OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
}


def _eval_ast(node):
    if isinstance(node, ast.Expression):
        return _eval_ast(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        return -_eval_ast(node.operand)
    if isinstance(node, ast.BinOp) and type(node.op) in OPS:
        return OPS[type(node.op)](_eval_ast(node.left), _eval_ast(node.right))
    raise ValueError("Unsupported math expression")


def get_current_time() -> str:
    """Return the current local date and time."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def calculate(expression: str) -> str:
    """Evaluate a basic math expression like '25 * 4 + 10'."""
    try:
        return str(_eval_ast(ast.parse(expression.strip(), mode="eval")))
    except Exception as err:
        return f"Math error: {err}"


_agent = None


def ask_agent(message: str) -> str:
    """Send a user message to the LangChain agent and return its reply."""
    global _agent

    api_key = (os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY") or "").strip()
    if not api_key:
        raise RuntimeError("GOOGLE_API_KEY is missing. Add it to .env or environment variables.")
    os.environ["GOOGLE_API_KEY"] = api_key

    if _agent is None:
        model = os.getenv("LLM_MODEL", "google_genai:gemini-3.5-flash-lite")
        _agent = create_agent(
            model=model,
            tools=[get_current_time, calculate],
            system_prompt="You are a helpful chatbot. Use tools for time or math when needed.",
        )

    result = _agent.invoke({"messages": [{"role": "user", "content": message}]})
    return result["messages"][-1].text


@app.get("/")
def home():
    return render_template("index.html")


@app.get("/health")
def health():
    return jsonify({"status": "ok"})


@app.post("/chat")
def chat():
    data = request.get_json(silent=True) or {}
    message = str(data.get("message", "")).strip()
    if not message:
        return jsonify({"error": "Message cannot be empty."}), 400

    try:
        return jsonify({"reply": ask_agent(message)})
    except Exception as err:
        return jsonify({"error": str(err)}), 500
