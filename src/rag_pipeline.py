"""
rag_pipeline.py
----------------
Wires the retriever and generation backend together into a single
`answer_question(query)` entry point used by both the demo app and the
evaluation script.

The generation backend is loaded lazily and cached at module scope so the
(possibly large) local HF model is only loaded into memory once per process,
not once per query.
"""

from __future__ import annotations

import os
import sys
from dataclasses import dataclass, field

from dotenv import load_dotenv

# Allow running this file directly (`python src/rag_pipeline.py`) as well as
# importing it as part of the `src` package.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.generation_backend import GenerationBackend, select_backend
from src.retriever import Retriever, RetrievedChunk

load_dotenv()  # picks up ANTHROPIC_API_KEY from a .env file if present

_retriever: Retriever | None = None
_backend: GenerationBackend | None = None


@dataclass
class RagAnswer:
    question: str
    answer: str
    backend_name: str
    sources: list[RetrievedChunk] = field(default_factory=list)


def get_retriever() -> Retriever:
    global _retriever
    if _retriever is None:
        _retriever = Retriever()
    return _retriever


def get_backend() -> GenerationBackend:
    global _backend
    if _backend is None:
        _backend = select_backend()
        print(f"[rag_pipeline] Using generation backend: {_backend.name}")
    return _backend


def answer_question(query: str, top_k: int = 4) -> RagAnswer:
    """Retrieve relevant chunks for `query` and generate a grounded answer."""
    retriever = get_retriever()
    backend = get_backend()

    sources = retriever.retrieve(query, top_k=top_k)
    answer_text = backend.generate(query, sources)

    return RagAnswer(
        question=query,
        answer=answer_text,
        backend_name=backend.name,
        sources=sources,
    )


if __name__ == "__main__":
    # Quick manual smoke test: `python -m src.rag_pipeline`
    for q in [
        "How many days of PTO do employees get and how does it grow over time?",
        "What happens if a customer's entire robot fleet goes down?",
    ]:
        result = answer_question(q)
        print(f"\nQ: {result.question}")
        print(f"A ({result.backend_name}): {result.answer}")
        print("Sources:")
        for s in result.sources:
            print(f"  - {s.source} (chunk {s.chunk_index}, score={s.score})")
