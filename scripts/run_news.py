"""Daily news job entry point (run by GitHub Actions cron).

Uses the Tavily search API (free tier) for web search; Tavily returns article
content inline, which we feed to Groq for summarization. Every item keeps its
original source URL for user verification.

Run:  python scripts/run_news.py
Env:  GROQ_API_KEY (summarize), TAVILY_API_KEY (search).
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, "src")

from cricket_coach.news_agent import build_news, save_news
from cricket_coach.llm import complete


def main():
    if not os.environ.get("GROQ_API_KEY"):
        print("GROQ_API_KEY missing — cannot summarize. Exiting.")
        return
    if not os.environ.get("TAVILY_API_KEY"):
        print("TAVILY_API_KEY missing — skipping live fetch.")
        return

    from tavily import TavilyClient
    client = TavilyClient(api_key=os.environ["TAVILY_API_KEY"])

    # Tavily returns {title, url, content}. We stash content on the result dict
    # and have fetch_fn read it back by URL, so build_news stays source-agnostic.
    _content_by_url: dict[str, str] = {}

    def search_fn(query: str):
        resp = client.search(query=query, max_results=3, topic="news")
        out = []
        for r in resp.get("results", []):
            url = r.get("url", "")
            if not url:
                continue
            _content_by_url[url] = r.get("content", "")
            out.append({
                "title": r.get("title", ""),
                "url": url,
                "source": url.split("/")[2] if "/" in url else url,
            })
        return out

    def fetch_fn(url: str) -> str:
        return _content_by_url.get(url, "")

    items = build_news(search_fn, fetch_fn, complete)
    save_news(items)
    print(f"Saved {len(items)} news items.")


if __name__ == "__main__":
    main()
