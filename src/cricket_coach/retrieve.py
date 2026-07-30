"""Hybrid retrieval over the coaching knowledge base.

BM25 (keyword) + dense (semantic) candidates, merged by Reciprocal Rank Fusion.

Uses the production libraries (rank-bm25, sentence-transformers) when installed,
and falls back to lightweight pure-Python/numpy implementations otherwise so the
pipeline is portable and testable in constrained environments. Models/index load
once as module-level singletons.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .config import CONFIG
from .knowledge import Chunk, load_chunks

_chunks: list[Chunk] | None = None
_bm25 = None
_encode = None          # callable: (list[str], normalize) -> np.ndarray
_doc_vecs = None


def _tokenize(text: str) -> list[str]:
    return [t for t in "".join(c.lower() if c.isalnum() else " " for c in text).split() if t]


def _build_bm25(corpus_tokens):
    try:
        from rank_bm25 import BM25Okapi
        return BM25Okapi(corpus_tokens)
    except Exception:
        from .bm25 import BM25
        return BM25(corpus_tokens)


def _build_encoder():
    try:
        from sentence_transformers import SentenceTransformer
        model = SentenceTransformer(CONFIG.model.embedder)
        return lambda texts, normalize_embeddings=True: np.asarray(
            model.encode(texts, normalize_embeddings=normalize_embeddings)
        )
    except Exception:
        from .embed_fallback import encode
        return encode


def _ensure_loaded():
    global _chunks, _bm25, _encode, _doc_vecs
    if _chunks is not None:
        return
    _chunks = load_chunks()
    _bm25 = _build_bm25([_tokenize(c.text) for c in _chunks])
    _encode = _build_encoder()
    _doc_vecs = _encode([c.text for c in _chunks], normalize_embeddings=True)


@dataclass
class Hit:
    chunk: Chunk
    score: float

    @property
    def citation(self) -> str:
        return self.chunk.cid


def _rrf(rankings: list[list[int]], k: int = 60) -> dict[int, float]:
    scores: dict[int, float] = {}
    for ranking in rankings:
        for rank, idx in enumerate(ranking):
            scores[idx] = scores.get(idx, 0.0) + 1.0 / (k + rank + 1)
    return scores


def retrieve(query: str, top_k: int | None = None) -> list[Hit]:
    _ensure_loaded()
    top_k = top_k or CONFIG.retrieval.top_k

    bm25_scores = np.asarray(_bm25.get_scores(_tokenize(query)))
    bm25_rank = list(np.argsort(bm25_scores)[::-1][: CONFIG.retrieval.bm25_candidates])

    qv = _encode([query], normalize_embeddings=True)[0]
    sims = _doc_vecs @ qv
    dense_rank = list(np.argsort(sims)[::-1][: CONFIG.retrieval.dense_candidates])

    fused = _rrf([bm25_rank, dense_rank])
    ordered = sorted(fused.items(), key=lambda kv: kv[1], reverse=True)[:top_k]
    return [Hit(chunk=_chunks[i], score=float(s)) for i, s in ordered]
