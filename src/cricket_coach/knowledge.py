"""Load the coaching knowledge base into citable chunks.

Each chunk is a markdown section headed `## [CITATION-ID] Title`. We keep the
citation id so generated advice can point back to a source, mirroring the
grounding approach used in the GDPR RAG project.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from .config import KNOWLEDGE_DIR

_HEADER = re.compile(r"^##\s*\[([A-Z0-9\-]+)\]\s*(.+?)\s*$", re.MULTILINE)


@dataclass
class Chunk:
    cid: str          # e.g. "BAT-GRIP-1"
    title: str        # e.g. "The Grip"
    text: str         # full section body
    source: str       # filename it came from (e.g. "batting")


def load_chunks() -> list[Chunk]:
    chunks: list[Chunk] = []
    for path in sorted(Path(KNOWLEDGE_DIR).glob("*.md")):
        raw = path.read_text(encoding="utf-8")
        matches = list(_HEADER.finditer(raw))
        for i, m in enumerate(matches):
            start = m.end()
            end = matches[i + 1].start() if i + 1 < len(matches) else len(raw)
            body = raw[start:end].strip()
            cid, title = m.group(1), m.group(2)
            chunks.append(Chunk(cid=cid, title=title,
                                text=f"{title}. {body}", source=path.stem))
    return chunks
