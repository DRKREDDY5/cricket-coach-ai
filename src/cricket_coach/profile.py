"""Player profile — the input that personalizes every plan."""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class PlayerProfile:
    role: str = "all-rounder"          # batsman / bowler / all-rounder / wicket-keeper
    level: str = "beginner"            # beginner / intermediate / advanced
    age_group: str = "adult"          # youth / teen / adult
    equipment: str = "minimal"         # none / minimal / full
    goal: str = "improve all-round"    # free text
    has_partner: bool = False          # can they practice with someone?
    has_space: bool = True             # open space available?

    def describe(self) -> str:
        gear = {
            "none": "no equipment (needs improvised alternatives)",
            "minimal": "minimal equipment (e.g. a ball and open space)",
            "full": "full equipment access",
        }.get(self.equipment, self.equipment)
        partner = "can practice with a partner" if self.has_partner else "practices solo"
        space = "has open space" if self.has_space else "limited space"
        return (
            f"a {self.level} {self.age_group} {self.role} who {partner}, {space}, "
            f"with {gear}. Goal: {self.goal}"
        )
