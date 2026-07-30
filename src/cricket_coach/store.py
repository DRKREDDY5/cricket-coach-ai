"""Supabase-backed persistence: auth + per-user progress.

Falls back to an in-memory store when Supabase isn't configured, so the app
still runs (single-session, no login) for local dev and demos.
"""
from __future__ import annotations

import os
from dataclasses import dataclass

from .levels import CURRICULUM, pass_threshold, total_challenges

SUPABASE_URL = os.environ.get("SUPABASE_URL", "")
SUPABASE_KEY = os.environ.get("SUPABASE_ANON_KEY", "")
ENABLED = bool(SUPABASE_URL and SUPABASE_KEY)

_client = None


def client():
    global _client
    if not ENABLED:
        return None
    if _client is None:
        from supabase import create_client
        _client = create_client(SUPABASE_URL, SUPABASE_KEY)
    return _client


# ── In-memory fallback (no Supabase configured) ────────────────────────────
_MEM: dict = {"challenges": {}, "profile": {}}


# ── Auth ───────────────────────────────────────────────────────────────────
def sign_up(email: str, password: str) -> tuple[bool, str]:
    c = client()
    if not c:
        return False, "Supabase not configured — running in local mode (no accounts)."
    try:
        c.auth.sign_up({"email": email, "password": password})
        return True, "Account created. Check your email to confirm, then log in."
    except Exception as e:
        return False, f"Sign-up failed: {e}"


def sign_in(email: str, password: str) -> tuple[bool, str, str | None]:
    """Returns (ok, message, user_id)."""
    c = client()
    if not c:
        return True, "Local mode — progress saved for this session only.", "local-user"
    try:
        res = c.auth.sign_in_with_password({"email": email, "password": password})
        uid = res.user.id if res.user else None
        return (True, "Signed in.", uid) if uid else (False, "Sign-in failed.", None)
    except Exception as e:
        return False, f"Sign-in failed: {e}", None


# ── Challenge completion ───────────────────────────────────────────────────
def set_challenge(user_id: str, skill: str, level: int,
                  challenge_key: str, passed: bool) -> None:
    c = client()
    if not c or user_id == "local-user":
        _MEM["challenges"][(user_id, skill, level, challenge_key)] = passed
        return
    try:
        c.table("challenge_log").upsert({
            "user_id": user_id, "skill": skill, "level": level,
            "challenge_key": challenge_key, "passed": passed,
        }, on_conflict="user_id,skill,level,challenge_key").execute()
    except Exception:
        _MEM["challenges"][(user_id, skill, level, challenge_key)] = passed


def get_passed(user_id: str, skill: str, level: int) -> set[str]:
    c = client()
    if not c or user_id == "local-user":
        return {k[3] for k, v in _MEM["challenges"].items()
                if v and k[0] == user_id and k[1] == skill and k[2] == level}
    try:
        res = (c.table("challenge_log")
               .select("challenge_key,passed")
               .eq("user_id", user_id).eq("skill", skill).eq("level", level)
               .execute())
        return {r["challenge_key"] for r in (res.data or []) if r.get("passed")}
    except Exception:
        return set()


# ── Level progression ──────────────────────────────────────────────────────
def is_level_cleared(user_id: str, skill: str, level: int) -> bool:
    passed = len(get_passed(user_id, skill, level))
    return passed >= pass_threshold(skill, level)


def highest_unlocked(user_id: str, skill: str) -> int:
    """Level 1 is always unlocked; each subsequent level unlocks when the
    previous is cleared."""
    unlocked = 1
    for lv in CURRICULUM.get(skill, []):
        if lv.number == 1:
            continue
        if is_level_cleared(user_id, skill, lv.number - 1):
            unlocked = lv.number
        else:
            break
    return unlocked


@dataclass
class SkillProgress:
    skill: str
    level: int
    passed: int
    total: int
    cleared: bool
    unlocked: bool


def progress_overview(user_id: str) -> list[SkillProgress]:
    out: list[SkillProgress] = []
    for skill, levels in CURRICULUM.items():
        top = highest_unlocked(user_id, skill)
        for lv in levels:
            passed = len(get_passed(user_id, skill, lv.number))
            out.append(SkillProgress(
                skill=skill, level=lv.number, passed=passed,
                total=total_challenges(skill, lv.number),
                cleared=is_level_cleared(user_id, skill, lv.number),
                unlocked=(lv.number <= top),
            ))
    return out


def overall_percent(user_id: str) -> int:
    all_p = progress_overview(user_id)
    total = sum(p.total for p in all_p)
    done  = sum(p.passed for p in all_p)
    return int(100 * done / total) if total else 0
