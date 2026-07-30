"""The Cricket Coach agent — LangGraph multi-step agent.

Graph: assess → retrieve → generate → END
             └→ escalate → END  (if injury/pain detected)

PERFORMANCE NOTE: the `assess` node deliberately does NOT make an LLM call.
Earlier it did (to "plan the focus"), which doubled latency for little benefit —
retrieval works fine on the raw question. `assess` still does the safety check
and routing, which is the agentic decision that matters. One LLM call per
request instead of two.
"""
from __future__ import annotations
from typing import TypedDict
from langgraph.graph import StateGraph, END
from .retrieve import retrieve, Hit
from .safety import needs_escalation, ESCALATION_MESSAGE
from .llm import complete
from .profile import PlayerProfile


class CoachState(TypedDict, total=False):
    question: str
    profile: PlayerProfile
    focus: str
    hits: list
    context: str
    answer: str
    citations: list
    escalated: bool


def assess_node(state: CoachState) -> CoachState:
    """Safety check + routing. No LLM call — this keeps latency low."""
    q = state["question"]
    if needs_escalation(q):
        return {"escalated": True}
    # Focus is derived from the profile + question directly (no LLM round-trip).
    profile = state.get("profile")
    role = profile.role if profile else "all-rounder"
    return {"focus": f"{role} — {q}", "escalated": False}


def retrieve_node(state: CoachState) -> CoachState:
    hits: list[Hit] = retrieve(state["question"])
    context = "\n\n".join(f"[{h.citation}] {h.chunk.text}" for h in hits)
    return {"hits": hits, "context": context}


def generate_node(state: CoachState) -> CoachState:
    profile = state.get("profile")
    profile_str = profile.describe() if profile else "an aspiring cricketer"
    system = """You are an expert cricket coach for players with NO access to coaching facilities.
Use ONLY the coaching notes provided. Structure your answer EXACTLY as:

**Quick take:** [1 sentence — encouraging, specific to them]

**Technique**
[2-4 sentences on the key technique points. Cite sources like [BAT-GRIP-1].]

**Your drill ladder**
🏏 **Level 1 — [name]:** [what to do] → *Challenge: [measurable target]*
🏏 **Level 2 — [name]:** [what to do] → *Challenge: [measurable target]*
🏏 **Level 3 — [name]:** [what to do] → *Challenge: [measurable target]*

**Equipment:** [what's needed + a low-cost/improvised alternative]

**Watch out for:** [2 common mistakes and the fix]

Be specific and practical. Keep it tight — no padding."""
    user = (
        f"Player: {profile_str}\n"
        f"Question: {state['question']}\n\n"
        f"Coaching notes:\n{state['context']}\n\n"
        "Write the plan:"
    )
    try:
        answer = complete(system, user, temperature=0.3)
    except Exception as e:
        answer = f"❌ Generation error: {e}"
    cids = [h.citation for h in state.get("hits", []) if h.citation in answer]
    return {"answer": answer, "citations": cids}


def escalate_node(state: CoachState) -> CoachState:
    return {"answer": ESCALATION_MESSAGE, "citations": [], "escalated": True}


def _route(state: CoachState) -> str:
    return "escalate" if state.get("escalated") else "retrieve"


def build_agent():
    g = StateGraph(CoachState)
    g.add_node("assess", assess_node)
    g.add_node("retrieve", retrieve_node)
    g.add_node("generate", generate_node)
    g.add_node("escalate", escalate_node)
    g.set_entry_point("assess")
    g.add_conditional_edges("assess", _route,
                            {"retrieve": "retrieve", "escalate": "escalate"})
    g.add_edge("retrieve", "generate")
    g.add_edge("generate", END)
    g.add_edge("escalate", END)
    return g.compile()
