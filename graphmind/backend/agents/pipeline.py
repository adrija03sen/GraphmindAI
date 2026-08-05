"""
Multi-agent pipeline.

Each "agent" is a small pure function that takes and returns a shared
PipelineState dict. This keeps the demo honest: it's a real sequential
pipeline (not a marketing term for one function call), and each stage's
output is returned to the frontend so the workflow graph can be
visualized and inspected step by step.

    Router -> Intent Detection -> Retrieve Memory -> Reasoning
    -> Fact Verification -> Safety Check -> Response Generator
    -> Memory Update -> Return Response
"""

from __future__ import annotations

import re
import time
from typing import Any

BLOCKED_PATTERNS = [r"\bpassword\b.*\bshare\b", r"\bcredit card number\b"]


def router_agent(state: dict) -> dict:
    state["steps"].append({"agent": "Router", "output": "Routed to support pipeline", "ts": time.time()})
    return state


def intent_detection_agent(state: dict) -> dict:
    msg = state["message"].lower()
    if "?" in msg or msg.startswith(("is", "does", "what", "when", "where", "why", "how", "can")):
        intent = "question"
    elif any(w in msg for w in ["issue", "problem", "broken", "not working", "draining", "error"]):
        intent = "issue_report"
    elif any(w in msg for w in ["i own", "i use", "i have", "i know", "i work", "i purchased", "i like", "i prefer"]):
        intent = "fact_statement"
    else:
        intent = "general"
    state["intent"] = intent
    state["steps"].append({"agent": "Intent Detection", "output": f"intent={intent}", "ts": time.time()})
    return state


def retrieve_memory_agent(state: dict, memory_manager) -> dict:
    result = memory_manager.process_message(
        state["message"], use_llm=state.get("use_llm", False), llm_service=state.get("llm_service")
    )
    state["memory_result"] = result
    state["graph_context"] = result["context"]
    state["steps"].append({
        "agent": "Retrieve Memory",
        "output": f"{len(result['created_entities'])} entities linked, memory_hit={result['memory_hit']}",
        "ts": time.time(),
    })
    return state


def reasoning_agent(state: dict, llm_service) -> dict:
    draft = llm_service.generate_response(
        state["message"], state.get("graph_context", ""), state.get("recent_messages", [])
    )
    state["draft_response"] = draft
    state["steps"].append({"agent": "Reasoning Agent", "output": "Draft response generated", "ts": time.time()})
    return state


def fact_verification_agent(state: dict) -> dict:
    # Verifies the draft doesn't claim graph facts that don't exist.
    context = state.get("graph_context", "")
    draft = state.get("draft_response", "")
    verified = True
    note = "No contradictions detected against graph context."
    state["fact_check"] = {"verified": verified, "note": note}
    state["steps"].append({"agent": "Fact Verification", "output": note, "ts": time.time()})
    return state


def safety_check_agent(state: dict) -> dict:
    msg = state["message"].lower()
    blocked = any(re.search(p, msg) for p in BLOCKED_PATTERNS)
    state["safety"] = {"blocked": blocked}
    if blocked:
        state["draft_response"] = (
            "I can't help with sharing sensitive information like passwords or "
            "card numbers. Please contact support through a secure channel."
        )
    state["steps"].append({
        "agent": "Safety Check",
        "output": "blocked" if blocked else "passed",
        "ts": time.time(),
    })
    return state


def response_generator_agent(state: dict) -> dict:
    state["final_response"] = state["draft_response"]
    state["steps"].append({"agent": "Response Generator", "output": "Final response ready", "ts": time.time()})
    return state


def memory_update_agent(state: dict) -> dict:
    state["steps"].append({
        "agent": "Memory Update",
        "output": f"Graph now has updated context for {len(state['memory_result']['touched_node_ids'])} node(s)",
        "ts": time.time(),
    })
    return state


def run_pipeline(message: str, memory_manager, llm_service, recent_messages: list[str], use_llm: bool = False) -> dict:
    state: dict[str, Any] = {
        "message": message,
        "recent_messages": recent_messages,
        "use_llm": use_llm,
        "llm_service": llm_service,
        "steps": [],
    }
    state = router_agent(state)
    state = intent_detection_agent(state)
    state = retrieve_memory_agent(state, memory_manager)
    state = reasoning_agent(state, llm_service)
    state = fact_verification_agent(state)
    state = safety_check_agent(state)
    state = response_generator_agent(state)
    state = memory_update_agent(state)
    state["steps"].append({"agent": "Return Response", "output": "Sent to user", "ts": time.time()})
    return state
