"""Convenience entry point: run the full agent on a question + profile."""
from __future__ import annotations

from .agent import build_agent
from .profile import PlayerProfile

_agent = None


def coach(question: str, profile: PlayerProfile | None = None) -> dict:
    global _agent
    if _agent is None:
        _agent = build_agent()
    state = {"question": question, "profile": profile or PlayerProfile()}
    return _agent.invoke(state)
