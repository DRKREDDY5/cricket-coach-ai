"""Safety gate: detect topics that need a real coach, physio, or doctor.

For a self-coached player with no supervision, injury/medical questions are the
highest-risk area. Rather than have the LLM improvise medical advice, we detect
these and force an escalation message. This mirrors the refusal logic from the
GDPR project, applied to physical safety instead of legal accuracy.
"""
from __future__ import annotations

_ESCALATE_TERMS = [
    "pain", "hurt", "injury", "injured", "sprain", "strain", "fracture",
    "swelling", "swollen", "dislocat", "concussion", "dizzy", "faint",
    "chronic", "surgery", "torn", "tear ", "snapped", "numb", "sharp pain",
    "can't move", "cannot move", "blood", "stress fracture",
]

ESCALATION_MESSAGE = (
    "This sounds like it may involve pain or injury, which is outside what a "
    "coaching guide should advise on. Please stop training the affected area and "
    "consult a qualified physiotherapist or doctor before continuing. Your long-term "
    "health matters far more than any single session — get it checked properly first."
)


def needs_escalation(text: str) -> bool:
    low = text.lower()
    return any(term in low for term in _ESCALATE_TERMS)
