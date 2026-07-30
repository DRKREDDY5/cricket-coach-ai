"""CLI demo: python scripts/demo.py "how do I start bowling with no equipment?" """
import sys
sys.path.insert(0, "src")
from cricket_coach.pipeline import coach
from cricket_coach.profile import PlayerProfile

q = sys.argv[1] if len(sys.argv) > 1 else "How do I improve my batting with no equipment?"
profile = PlayerProfile(role="all-rounder", level="beginner", equipment="none",
                        goal="become a good all-round cricketer", has_partner=False)
result = coach(q, profile)
print("Q:", q, "\n")
print(result["answer"], "\n")
if result.get("citations"):
    print("Sources:", ", ".join(dict.fromkeys(result["citations"])))
