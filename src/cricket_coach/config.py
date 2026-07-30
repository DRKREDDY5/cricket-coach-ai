"""Central configuration for the Cricket Coach agent."""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()  # read GROQ_API_KEY etc. from .env locally; HF injects it as env var

ROOT = Path(__file__).resolve().parents[2]
KNOWLEDGE_DIR = ROOT / "data" / "knowledge"


@dataclass(frozen=True)
class ModelConfig:
    embedder: str = "all-MiniLM-L6-v2"
    llm_model: str = os.getenv("LLM_MODEL", "llama-3.1-8b-instant")


@dataclass(frozen=True)
class RetrievalConfig:
    top_k: int = 6            # chunks passed to the generator
    bm25_candidates: int = 12
    dense_candidates: int = 12


@dataclass(frozen=True)
class Config:
    model: ModelConfig = field(default_factory=ModelConfig)
    retrieval: RetrievalConfig = field(default_factory=RetrievalConfig)


CONFIG = Config()
