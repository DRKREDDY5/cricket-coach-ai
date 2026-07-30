---
title: Cricket Coach for Everyone
emoji: 🏏
colorFrom: green
colorTo: yellow
sdk: gradio
sdk_version: 5.9.1
app_file: app.py
pinned: false
---

# 🏏 Cricket Coach for Everyone

An AI development coach for aspiring cricketers — built especially for players
**without access to coaching facilities**, including in rural areas.

Two agents in one app:

**1. Coaching agent (LangGraph).** Takes a player profile (role, level, equipment,
goals) and produces a personalized, grounded development plan — batting, bowling,
fielding, keeping, and fitness. Advice is **cited** from a curated coaching
knowledge base, **equipment-aware** (with low-cost / improvised alternatives), and
structured as **gamified levels**. A safety gate escalates anything involving pain
or injury to a qualified professional instead of giving medical advice.

Flow: `assess → retrieve (hybrid BM25 + dense RAG) → generate → (escalate if injury)`

**2. News agent (scheduled).** A daily GitHub Actions cron job fetches cricket
**selection/trial announcements**, summarizes each, and **always links the original
source** for verification. Results are cached to `news/news.json`, which the app reads.

## Not a substitute for professional coaching
Guidance is educational and grounded in general coaching principles. Anything
involving pain, injury, or medical concerns should be assessed by a qualified
coach or physiotherapist.

## Future work
Video-based technique analysis (pose estimation) is a planned future phase — it
requires computer-vision models beyond this project's current scope, and is
deliberately left out rather than shipped as unreliable feedback.

## Stack
LangGraph · Groq (Llama 3.3-70B) · sentence-transformers · hybrid retrieval (BM25 + dense + RRF) · Gradio · GitHub Actions · Tavily
