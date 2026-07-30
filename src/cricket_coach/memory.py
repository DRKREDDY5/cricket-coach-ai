"""Progress memory — logs practice sessions so plans can adapt over time.

Simple JSON-backed store keyed by player id. In a hosted demo this persists for
the session; the interface is deliberately small so it could be swapped for a
real database without touching the agent.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from datetime import date
from pathlib import Path


@dataclass
class ProgressEntry:
    day: str
    focus: str
    note: str


@dataclass
class Progress:
    player_id: str
    entries: list = field(default_factory=list)

    def add(self, focus: str, note: str) -> None:
        self.entries.append(asdict(ProgressEntry(str(date.today()), focus, note)))

    def summary(self) -> str:
        if not self.entries:
            return "No practice logged yet."
        recent = self.entries[-5:]
        return "Recent practice:\n" + "\n".join(
            f"- {e['day']}: {e['focus']} — {e['note']}" for e in recent
        )


class MemoryStore:
    def __init__(self, path: str = "/tmp/cricket_progress.json"):
        self.path = Path(path)
        self._data: dict = {}
        if self.path.exists():
            try:
                self._data = json.loads(self.path.read_text())
            except Exception:
                self._data = {}

    def get(self, player_id: str) -> Progress:
        raw = self._data.get(player_id, {"player_id": player_id, "entries": []})
        return Progress(player_id=player_id, entries=raw.get("entries", []))

    def save(self, progress: Progress) -> None:
        self._data[progress.player_id] = {"player_id": progress.player_id,
                                          "entries": progress.entries}
        try:
            self.path.write_text(json.dumps(self._data, indent=2))
        except Exception:
            pass
