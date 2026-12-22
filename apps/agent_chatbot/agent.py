"""LangChain agent setup and simple input/output helper."""

from __future__ import annotations

import ast
from datetime import datetime
import operator
import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from langchain.agents import create_agent

_BASE_DIR = Path(__file__).resolve().parent
for _env_path in (_BASE_DIR.parent / ".env", _BASE_DIR / ".env"):
    if _env_path.exists():
        load_dotenv(dotenv_path=_env_path, override=True)

_BINARY_OPERATORS: dict[type[ast.operator], Any] = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}

_UNARY_OPERATORS: dict[type[ast.unaryop], Any] = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}

_SYSTEM_PROMPT = (
    "You are a helpful, concise agentic chatbot. "
    "Use your tools when a question needs the current time or arithmetic calculations, "
    "and answer general questions directly."
)


def _eval_math_node(node: ast.AST) -> float | int:
    """Safely evaluate a numeric AST expression node."""
    if isinstance(node, ast.Expression):
        return _eval_math_node(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY_OPERATORS:
        return _UNARY_OPERATORS[type(node.op)](_eval_math_node(node.operand))
    if isinstance(node, ast.BinOp) and type(node.op) in _BINARY_OPERATORS:
        left = _eval_math_node(node.left)
        right = _eval_math_node(node.right)
        return _BINARY_OPERATORS[type(node.op)](left, right)
    raise ValueError("Unsupported mathematical expression.")


def get_current_time() -> str:
    """Get the current local date and time."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def calculate(expression: str) -> str:
    """Evaluate a basic arithmetic expression such as '25 * 4 + 10'."""
    try:
        parsed = ast.parse(expression.strip(), mode="eval")
        result = _eval_math_node(parsed)
        return str(result)
    except Exception as exc:
        return f"Could not evaluate '{expression}': {exc}"


_agent = None


def get_agent():
    """Return a cached LangChain agent created with langchain.agents.create_agent."""
    global _agent
    if _agent is None:
        model_name = os.getenv("LLM_MODEL", "google_genai:gemini-3.5-flash-lite")
        _agent = create_agent(
            model=model_name,
            tools=[get_current_time, calculate],
            system_prompt=_SYSTEM_PROMPT,
        )
    return _agent


def _extract_text(message: Any) -> str:
    """Extract plain text from a LangChain message object or dict."""
    text = getattr(message, "text", None)
    if isinstance(text, str) and text:
        return text

    content = (
        message.get("content", "")
        if isinstance(message, dict)
        else getattr(message, "content", "")
    )
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = [
            block.get("text", "") if isinstance(block, dict) else str(block)
            for block in content
        ]
        return "\n".join(part for part in parts if part).strip()
    return str(content)


def ask_agent(user_message: str) -> str:
    """Send a user message to the agent and return the final text response."""
    cleaned = user_message.strip()
    if not cleaned:
        raise ValueError("Message cannot be empty.")

    model_name = os.getenv("LLM_MODEL", "google_genai:gemini-3.5-flash-lite")
    if model_name.startswith("google_genai:"):
        api_key = (os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY") or "").strip()
        if not api_key or api_key == "your_google_api_key_here":
            raise RuntimeError(
                "GOOGLE_API_KEY is not set. Add it to .env or your environment variables."
            )
        os.environ["GOOGLE_API_KEY"] = api_key

    agent = get_agent()
    result = agent.invoke({"messages": [{"role": "user", "content": cleaned}]})
    messages = result.get("messages", [])
    if not messages:
        return ""
    return _extract_text(messages[-1])
