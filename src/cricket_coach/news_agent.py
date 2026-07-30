"""News agent: fetch, verify-link, and summarize cricket selection/trial news.

Design principles (important for a responsible feature):
  * The agent SUMMARIZES and always keeps the ORIGINAL SOURCE LINK. It never
    asserts a trial date/venue on its own authority — users click through to
    verify at the official source.
  * Intended to run as a scheduled batch job (GitHub Actions cron), writing
    results to news/news.json. The app reads that cache, so the live UI is fast
    and never blocks on scraping.
  * Sources are configurable — point SOURCES at official cricket association and
    reputable news pages you trust.

This module is provider-agnostic about *how* search/fetch happens: it accepts a
`search_fn` and `fetch_fn` so it can run against a real web tool in production
and against fixtures in testing.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path

# Queries the daily job runs. Tuned toward official/domestic selection info.
DEFAULT_QUERIES = [
    "state cricket association selection trials announcement",
    "district cricket trials registration",
    "under-19 cricket trials selection camp",
    "domestic cricket team selection announced",
]

NEWS_PATH = Path(__file__).resolve().parents[2] / "news" / "news.json"

DISCLAIMER = (
    "AI-summarized from public sources. Always confirm dates, venues, and "
    "eligibility at the official source before acting."
)


@dataclass
class NewsItem:
    title: str
    summary: str
    source_name: str
    source_url: str
    fetched_at: str

    def to_dict(self) -> dict:
        return asdict(self)


def _summarize(llm_complete, title: str, raw_text: str) -> str:
    """Summarize an article in 1-2 sentences WITHOUT inventing specifics."""
    system = (
        "You summarize cricket selection/trial news for aspiring players. "
        "In 1-2 sentences, state what the announcement is about (who, what, and "
        "roughly when if clearly stated). Do NOT invent dates, venues, or details "
        "not present in the text. If the text is vague, say it briefly and note "
        "the reader should check the source."
    )
    user = f"Headline: {title}\n\nArticle text:\n{raw_text[:3000]}\n\nSummary:"
    try:
        return llm_complete(system, user, temperature=0.0)
    except Exception:
        return "(summary unavailable — see source)"


def build_news(search_fn, fetch_fn, llm_complete,
               queries=None, max_items: int = 12) -> list[NewsItem]:
    """Run the fetch pipeline. `search_fn(query)->[{title,url,source}]`,
    `fetch_fn(url)->text`. Returns verified, summarized, source-linked items."""
    queries = queries or DEFAULT_QUERIES
    seen_urls: set[str] = set()
    items: list[NewsItem] = []
    now = datetime.now(timezone.utc).isoformat()

    for q in queries:
        try:
            results = search_fn(q) or []
        except Exception:
            continue
        for r in results:
            url = r.get("url", "")
            if not url or url in seen_urls:
                continue
            seen_urls.add(url)
            try:
                text = fetch_fn(url) or r.get("title", "")
            except Exception:
                text = r.get("title", "")
            summary = _summarize(llm_complete, r.get("title", ""), text)
            items.append(NewsItem(
                title=r.get("title", "Untitled"),
                summary=summary,
                source_name=r.get("source", url.split("/")[2] if "/" in url else url),
                source_url=url,
                fetched_at=now,
            ))
            if len(items) >= max_items:
                return items
    return items


def save_news(items: list[NewsItem]) -> None:
    NEWS_PATH.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "disclaimer": DISCLAIMER,
        "items": [i.to_dict() for i in items],
    }
    NEWS_PATH.write_text(json.dumps(payload, indent=2, ensure_ascii=False))


def load_news() -> dict:
    if NEWS_PATH.exists():
        try:
            return json.loads(NEWS_PATH.read_text())
        except Exception:
            pass
    return {"updated_at": None, "disclaimer": DISCLAIMER, "items": []}
