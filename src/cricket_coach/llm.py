"""LLM completion via Groq — text and vision, 100% free tier.

Text model:  llama-3.3-70b-versatile  (coaching answers, skill assessment)
Vision model: meta-llama/llama-4-scout-17b-16e-instruct (photo analysis)

Both use the same GROQ_API_KEY — no other API key needed.
"""
from __future__ import annotations
import os
from .config import CONFIG


def complete(system: str, user: str, temperature: float = 0.3) -> str:
    """Text completion for coaching answers and skill assessment."""
    from groq import Groq
    client = Groq(api_key=os.environ["GROQ_API_KEY"])
    resp = client.chat.completions.create(
        model=CONFIG.model.llm_model,
        messages=[
            {"role": "system", "content": system},
            {"role": "user",   "content": user},
        ],
        temperature=temperature,
    )
    return (resp.choices[0].message.content or "").strip()


def complete_vision(system: str, image_b64: str,
                    image_mime: str, user: str) -> str:
    """Vision completion for photo technique analysis — free via Groq.

    Uses llama-4-scout which supports base64 image inputs on the free tier.
    Falls back to a clear message if the key is missing.
    """
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        return "❌ GROQ_API_KEY not found — check your .env file."

    from groq import Groq
    client = Groq(api_key=api_key)

    try:
        resp = client.chat.completions.create(
            model="meta-llama/llama-4-scout-17b-16e-instruct",
            messages=[
                {"role": "system", "content": system},
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:{image_mime};base64,{image_b64}"
                            },
                        },
                        {"type": "text", "text": user},
                    ],
                },
            ],
            temperature=0.3,
            max_tokens=1024,
        )
        return (resp.choices[0].message.content or "").strip()
    except Exception as e:
        return (
            f"📷 Photo analysis error: {e}\n\n"
            "This usually means the vision model is temporarily unavailable "
            "on the free tier. Try again in a moment, or describe your technique "
            "in the Coach tab instead."
        )
