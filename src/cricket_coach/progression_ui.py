"""Rendering helpers for the gamified progression UI.

Pure functions that turn a user's progress into HTML/markdown — no Gradio here,
so they're testable and reusable. The app wires these into components.
"""
from __future__ import annotations

from .levels import CURRICULUM, get_level, pass_threshold
from .store import get_passed, highest_unlocked, is_level_cleared, overall_percent


def progress_bar_html(percent: int) -> str:
    return (
        f'<div style="background:#f0e4d4;border-radius:100px;height:14px;overflow:hidden;'
        f'border:1px solid #ddc4a8;">'
        f'<div style="width:{percent}%;height:100%;'
        f'background:linear-gradient(90deg,#ff8a3d,#e8590c);border-radius:100px;'
        f'transition:width .4s;"></div></div>'
        f'<div style="text-align:center;color:#8b6040;font-size:.8rem;margin-top:4px;">'
        f'{percent}% of your cricket journey complete</div>'
    )


def skill_map_html(user_id: str, skill: str) -> str:
    """Render the 4-level journey for one skill: locked/unlocked/cleared."""
    top = highest_unlocked(user_id, skill)
    cells = []
    for lv in CURRICULUM.get(skill, []):
        passed = len(get_passed(user_id, skill, lv.number))
        total  = len(lv.challenges)
        cleared = is_level_cleared(user_id, skill, lv.number)
        unlocked = lv.number <= top

        if cleared:
            icon, border, bg, txt = "🏆", "#2d6a1e", "#eef7e8", "#2d6a1e"
        elif unlocked:
            icon, border, bg, txt = "▶️", "#e8590c", "#fff0e6", "#c2410c"
        else:
            icon, border, bg, txt = "🔒", "#ddc4a8", "#f5ede4", "#a89680"

        cells.append(
            f'<div style="flex:1;min-width:150px;border:2px solid {border};background:{bg};'
            f'border-radius:12px;padding:14px;text-align:center;">'
            f'<div style="font-size:1.5rem">{icon}</div>'
            f'<div style="font-weight:700;color:{txt};font-size:.9rem;margin-top:4px">'
            f'Level {lv.number}</div>'
            f'<div style="color:{txt};font-size:.78rem;margin-bottom:6px">{lv.name}</div>'
            f'<div style="color:{txt};font-size:.72rem">{passed}/{total} challenges</div>'
            f'</div>'
        )
    return (
        f'<div style="display:flex;gap:10px;flex-wrap:wrap;margin:12px 0">'
        + "".join(cells) + '</div>'
    )


def level_detail_md(skill: str, level: int, passed_keys: set[str]) -> str:
    """Markdown detail for a single level: drills + challenges with pass state."""
    lv = get_level(skill, level)
    if not lv:
        return "_Level not found._"
    need = pass_threshold(skill, level)
    lines = [
        f"### {skill.title()} · Level {lv.number} — {lv.name}",
        f"*{lv.summary}*  \n**Clear {need} of {len(lv.challenges)} challenges to unlock the next level.**\n",
        "**🥅 Drills to practice:**",
    ]
    for d in lv.drills:
        lines.append(f"- {d}")
    lines.append("\n**🎯 Challenges:**")
    for ch in lv.challenges:
        mark = "✅" if ch.key in passed_keys else "⬜"
        lines.append(f"{mark} **{ch.text}** — *{ch.target}*")
    return "\n".join(lines)
