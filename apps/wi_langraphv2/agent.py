"""LangGraph workflow for Next Candidate."""
from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from typing import List, TypedDict

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import END, START, StateGraph

from prompts import (
    layman_messages,
    naukri_messages,
    pitch_messages,
    target_messages,
)

_BASE_DIR = Path(__file__).resolve().parent
_ENV_PATH = _BASE_DIR / ".env"
if _ENV_PATH.exists():
    load_dotenv(dotenv_path=_ENV_PATH, override=True)


# 1. Shared Graph State
class RoleState(TypedDict, total=False):
    role: str
    layman_summary: str
    target_companies_and_designations: List[str]
    naukri_search_query: str
    candidate_pitch_60s: str


@lru_cache(maxsize=1)
def get_llm() -> ChatGoogleGenerativeAI:
    model_name = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")

    if not api_key:
        raise ValueError(f"API key not found! Checked .env at: {_ENV_PATH}")

    # Strip accidental quotes/whitespace from .env
    api_key = api_key.strip().strip('"').strip("'")

    # Quick sanity check in terminal (safe: only prints length & prefix)
    print(f"Loaded key: {api_key[:6]}... (len={len(api_key)}) | Model: {model_name}")

    return ChatGoogleGenerativeAI(model=model_name, api_key=api_key)


# 2. Nodes
def layman_explainer_node(state: RoleState) -> dict:
    resp = get_llm().invoke(layman_messages(state["role"]))
    return {"layman_summary": _extract_text(resp.content)}


def target_companies_node(state: RoleState) -> dict:
    resp = get_llm().invoke(target_messages(state["role"], state["layman_summary"]))
    return {"target_companies_and_designations": _extract_text(resp.content)}


def naukri_search_node(state: RoleState) -> dict:
    resp = get_llm().invoke(naukri_messages(state["role"], state["layman_summary"]))
    return {"naukri_search_query": _extract_text(resp.content)}


def pitch_node(state: RoleState) -> dict:
    resp = get_llm().invoke(pitch_messages(state["role"], state["layman_summary"]))
    return {"candidate_pitch_60s": _extract_text(resp.content)}


# 3. Compile Graph
@lru_cache(maxsize=1)
def get_role_graph():
    builder = StateGraph(RoleState)

    builder.add_node("layman_explainer", layman_explainer_node)
    builder.add_node("target_companies", target_companies_node)
    builder.add_node("naukri_search", naukri_search_node)
    builder.add_node("pitch_60s", pitch_node)

    builder.add_edge(START, "layman_explainer")

    # Fan-out: run these 3 nodes in parallel after layman_explainer finishes
    builder.add_edge("layman_explainer", "target_companies")
    builder.add_edge("layman_explainer", "naukri_search")
    builder.add_edge("layman_explainer", "pitch_60s")

    # Fan-in to END
    builder.add_edge("target_companies", END)
    builder.add_edge("naukri_search", END)
    builder.add_edge("pitch_60s", END)

    return builder.compile()


def analyze_job_role(role: str) -> RoleState:
    """Invoke the compiled LangGraph workflow and return the final state."""
    graph = get_role_graph()
    return graph.invoke({"role": role})

def _extract_text(content) -> str:
    """Safely extract plain text from LangChain AIMessage content."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict) and "text" in item:
                parts.append(item["text"])
        return "\n".join(parts)
    return str(content)
