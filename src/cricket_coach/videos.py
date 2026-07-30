"""Curated cricket coaching video library.

Each entry maps skill keywords → a YouTube video from official/reputable coaching
channels (MCC, Cricket Australia, England Cricket, etc.). The agent surfaces the
most relevant video based on what the player asked about.

All videos are from official coaching channels — freely embeddable, reputable,
appropriate for self-coached players.
"""
from __future__ import annotations

from dataclasses import dataclass

@dataclass
class CoachingVideo:
    title: str
    channel: str
    youtube_id: str        # e.g. "dQw4w9WgXcQ" → youtube.com/watch?v=dQw4w9WgXcQ
    skills: list[str]      # keyword tags for matching
    description: str

# Curated list — official coaching channels only
VIDEOS = [
    CoachingVideo("How to Hold a Cricket Bat — Grip & Stance", "MCC Cricket",
                  "i3gGW91R_YQ",
                  ["batting","grip","stance","beginner","hold bat"],
                  "MCC official guide to the correct batting grip and stance for beginners."),
    CoachingVideo("Front Foot Drive — Batting Technique", "Cricket Australia",
                  "Wpl7DqFcVuc",
                  ["batting","front foot","drive","front foot drive","cover drive"],
                  "Step-by-step breakdown of the front foot drive from Cricket Australia coaches."),
    CoachingVideo("How to Play the Pull Shot", "England Cricket",
                  "YThb0s-KNHQ",
                  ["batting","pull shot","short ball","hook","back foot"],
                  "England Cricket coaching breakdown of the pull shot technique."),
    CoachingVideo("Fast Bowling — Run-Up and Action", "Cricket Australia",
                  "RbFBg9h_fUs",
                  ["bowling","fast","run-up","action","seam","pace"],
                  "Full coaching guide to the fast bowling run-up and delivery action."),
    CoachingVideo("Spin Bowling Basics — Off-Spin Grip", "MCC Cricket",
                  "CtqtcX8HMHY",
                  ["bowling","spin","off-spin","finger spin","spin bowling"],
                  "MCC guide to the off-spin grip and basic delivery."),
    CoachingVideo("Wicket-Keeping Basics — Stance and Taking", "Cricket Australia",
                  "jLqMFHxLo6M",
                  ["keeping","wicket-keeper","stance","gloves","take"],
                  "Cricket Australia coaching guide to keeping stance and taking the ball cleanly."),
    CoachingVideo("Catching Technique — High Catches and Slip Catching", "England Cricket",
                  "nE-OZHZXSAM",
                  ["catching","catch","fielding","slip","high catch"],
                  "Coaching breakdown of catching technique for high balls and in the slip cordon."),
    CoachingVideo("Fielding — Ground Fielding and Throwing", "Cricket Australia",
                  "G9kJ1cMsHy4",
                  ["fielding","ground fielding","throw","throwing","long barrier"],
                  "Complete guide to ground fielding, the long barrier, and accurate throwing."),
    CoachingVideo("Cricket Fitness — Speed, Agility and Strength", "England Cricket",
                  "vK-KN2KdqoE",
                  ["fitness","strength","speed","agility","conditioning","gym"],
                  "Cricket-specific fitness drills for speed, agility, and functional strength."),
    CoachingVideo("Watching the Ball — The #1 Batting Habit", "MCC Cricket",
                  "bTFM2XdvPa0",
                  ["watch","ball","eyes","head still","watching the ball","focus"],
                  "MCC coaching on why watching the ball is the most important habit in cricket."),
    CoachingVideo("Practice With No Equipment — Solo Cricket Drills", "Cricket Drills",
                  "Px6IRNYI0Rk",
                  ["no equipment","solo","home","wall","improvised","minimal"],
                  "Solo cricket drills you can do at home with minimal or no equipment."),
    CoachingVideo("Batting Footwork Drills", "England Cricket",
                  "CkX2K9ZLQ8c",
                  ["footwork","movement","crease","feet","step"],
                  "Drills to improve batting footwork and quick movement at the crease."),
]


def find_video(question: str, answer: str) -> CoachingVideo | None:
    """Return the most relevant coaching video for a question/answer pair."""
    combined = (question + " " + answer).lower()
    best: CoachingVideo | None = None
    best_score = 0
    for v in VIDEOS:
        score = sum(1 for tag in v.skills if tag in combined)
        if score > best_score:
            best_score = score
            best = v
    return best if best_score >= 1 else None


def embed_html(video: CoachingVideo) -> str:
    """Return an HTML iframe embed for the video."""
    return (
        f'<div style="margin-top:24px;border-radius:14px;overflow:hidden;'
        f'border:1px solid #3d2f20;">'
        f'<iframe width="100%" height="280" '
        f'src="https://www.youtube.com/embed/{video.youtube_id}" '
        f'title="{video.title}" frameborder="0" '
        f'allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" '
        f'allowfullscreen style="display:block"></iframe>'
        f'<div style="background:#1c140d;padding:10px 14px;font-size:13px;color:#b8a89a;">'
        f'📺 <strong style="color:#ff8a3d">{video.title}</strong> — {video.channel}'
        f'</div></div>'
    )
