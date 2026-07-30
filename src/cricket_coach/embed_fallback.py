"""Tiny deterministic bag-of-words hashing embedder — a FALLBACK ONLY.

When sentence-transformers is unavailable (e.g. offline dev), this provides a
crude semantic-ish vector so the pipeline runs end to end. In production
(local machine / HF Space) the real MiniLM embedder is used instead.
"""
from __future__ import annotations

import numpy as np

DIM = 512


def _tokenize(text: str) -> list[str]:
    return [t for t in "".join(c.lower() if c.isalnum() else " " for c in text).split() if t]


def encode(texts: list[str], normalize_embeddings: bool = True) -> np.ndarray:
    vecs = np.zeros((len(texts), DIM), dtype=np.float32)
    for i, t in enumerate(texts):
        for tok in _tokenize(t):
            vecs[i, hash(tok) % DIM] += 1.0
    if normalize_embeddings:
        norms = np.linalg.norm(vecs, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        vecs = vecs / norms
    return vecs
