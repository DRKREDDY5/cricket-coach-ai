"""Skill verification — two honest mechanisms:

A) Self-assessment checklist: player answers specific technique questions,
   agent reviews and decides if they're ready to advance to the next level.

B) Photo analysis: player uploads a photo of their stance/grip, Claude vision
   gives specific honest feedback on what it can actually see.

Both are framed honestly — not "AI grades your technique perfectly" but
"here's what we can assess from your answers / from this photo."
"""
from __future__ import annotations

import base64
import os
from dataclasses import dataclass


# ── Self-assessment questions per skill + level ─────────────────────────────

CHECKLISTS: dict[str, dict[str, list[str]]] = {
    "batting": {
        "Level 1 — Foundations": [
            "Can you hold the bat with both Vs aligned down the spine without being told?",
            "Can you stand in a balanced side-on stance for 30 seconds without wobbling?",
            "Can you hit a hanging ball (ball-in-sock) 7 out of 10 times watching it onto the bat?",
            "Can you shadow bat a front drive and back defence with correct footwork — no ball?",
        ],
        "Level 2 — Control": [
            "Can you hit 8 out of 10 front foot drives with a straight bat and head still?",
            "Can you defend 8 consecutive deliveries off a wall without losing control?",
            "Can you keep your head still and watch the ball onto the bat — confirmed by a partner or video?",
            "Can you move your front foot to the pitch of the ball before playing a drive?",
        ],
        "Level 3 — Attack": [
            "Can you hit through 3 different gaps consistently in 10 balls?",
            "Can you play a pull shot off a short delivery with your weight fully on the back foot?",
            "Can you judge which balls to leave outside off stump 7/10 times?",
            "Can you call your shot out loud before you play it and execute correctly?",
        ],
    },
    "bowling": {
        "Level 1 — Foundations": [
            "Can you hold the ball with the seam upright and fingers correctly placed every time?",
            "Can you complete your run-up and arrive at the crease in a balanced position consistently?",
            "Can you land 4 out of 10 deliveries on a good-length target marker?",
            "Can you bowl 6 balls in a row without a no-ball or wide?",
        ],
        "Level 2 — Control": [
            "Can you land 6 out of 10 deliveries on a good-length target?",
            "Can you bowl a full over (6 balls) on one line — off stump or just outside?",
            "Can you bowl 6 balls in a row on target (the six-in-a-row challenge)?",
            "Can you vary your pace noticeably while keeping the same action?",
        ],
        "Level 3 — Attack": [
            "Can you bowl a planned over — mixing lengths deliberately?",
            "Can you bowl a consistent outswing or off-cutter at will?",
            "Can you set a field trap and execute the plan for 3 consecutive deliveries?",
        ],
    },
    "fielding": {
        "Level 1 — Foundations": [
            "Can you use the long-barrier correctly on every rolling ball — body behind it?",
            "Can you take 8 out of 10 wall-rebound catches watching the ball into your hands?",
            "Can you throw at a target from 10 metres and hit it 5 out of 10 times?",
        ],
        "Level 2 — Control": [
            "Can you field a rolling ball and throw accurately at the stumps in one motion?",
            "Can you take 10 catches in a row without a drop (wall rebounds or partner)?",
            "Can you hit a single stump from 15 metres 5 out of 10 times?",
        ],
    },
    "keeping": {
        "Level 1 — Foundations": [
            "Can you hold the low keeping crouch for 30 seconds with gloves together?",
            "Can you take 10 rolling balls cleanly into soft hands without fumbling?",
            "Can you rise with the ball and take it cleanly on 8 out of 10 underarm feeds?",
        ],
        "Level 2 — Control": [
            "Can you take balls from left and right angles cleanly — moving your feet first?",
            "Can you complete a take-and-stump in one fluid motion 7 out of 10 times?",
            "Can you watch every ball out of the 'bowler's hand' and track it into your gloves?",
        ],
    },
    "fitness": {
        "Level 1 — Foundations": [
            "Can you complete a proper cricket warm-up (jog + dynamic stretches) before every session?",
            "Can you do 20 push-ups, 20 squats, and a 60-second plank without stopping?",
            "Can you sprint a pitch-length (22 yards) and back 5 times with short rest?",
        ],
        "Level 2 — Control": [
            "Can you complete 10 pitch-length sprints in under 25 seconds total?",
            "Can you hold a plank for 90 seconds and do 30 squats?",
            "Have you trained 4+ days this week with at least one rest day?",
        ],
    },
}


@dataclass
class AssessmentResult:
    skill: str
    level: str
    answers: list[bool]
    ready_to_advance: bool
    feedback: str
    weak_areas: list[str]


def evaluate_checklist(skill: str, level: str,
                       answers: list[bool], llm_complete) -> AssessmentResult:
    """Agent reviews checklist answers and gives a verdict."""
    questions = CHECKLISTS.get(skill, {}).get(level, [])
    passed = sum(answers)
    total  = len(questions)
    weak   = [q for q, a in zip(questions, answers) if not a]

    system = (
        "You are a cricket development coach reviewing a player's self-assessment. "
        "Be encouraging but honest. Give specific, actionable feedback."
    )
    qa_text = "\n".join(
        f"{'✅' if a else '❌'} {q}"
        for q, a in zip(questions, answers)
    )
    verdict = "READY" if passed >= max(1, total * 0.75) else "NOT YET"
    user = (
        f"Skill: {skill.title()} | Level: {level}\n\n"
        f"Player self-assessment ({passed}/{total} passed):\n{qa_text}\n\n"
        f"Verdict: {verdict}\n\n"
        "Write 2-3 sentences: acknowledge what they've done well, be specific about "
        "what to work on if not ready, and give one concrete next step."
    )
    try:
        feedback = llm_complete(system, user, temperature=0.3)
    except Exception as e:
        feedback = f"(feedback unavailable: {e})"

    return AssessmentResult(
        skill=skill, level=level, answers=answers,
        ready_to_advance=(passed >= max(1, total * 0.75)),
        feedback=feedback, weak_areas=weak
    )


# ── Photo analysis (Option B) ───────────────────────────────────────────────

PHOTO_SYSTEM = """You are a cricket coach giving feedback from a single photograph.

Be SPECIFIC about what you can actually see. Do NOT invent details not visible.

Structure your response as:
**What I can see:** [describe the specific body positions, grip, stance visible]
**Positives:** [what looks correct — be specific]
**Suggestions:** [1-3 specific adjustments based on what's visible]
**Limitation:** Always end with: "This is rough feedback from a static photo — a qualified coach watching you move will give far more accurate guidance."

If the image is not cricket-related or too unclear, say so honestly."""


def analyse_photo(image_path: str, skill_context: str, llm_complete_vision) -> str:
    """Analyse a player's technique photo using vision."""
    try:
        with open(image_path, "rb") as f:
            b64 = base64.b64encode(f.read()).decode()
        # detect format
        ext = image_path.lower().split(".")[-1]
        mime = {"jpg": "image/jpeg", "jpeg": "image/jpeg",
                "png": "image/png", "webp": "image/webp"}.get(ext, "image/jpeg")
        return llm_complete_vision(
            system=PHOTO_SYSTEM,
            image_b64=b64,
            image_mime=mime,
            user=f"Please analyse this cricket technique photo. Context: {skill_context}",
        )
    except Exception as e:
        return f"❌ Photo analysis error: {e}"
