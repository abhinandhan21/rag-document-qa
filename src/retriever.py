"""
retriever.py
------------
Given a natural-language query, embeds it with the same sentence-transformers
model used at ingestion time and retrieves the top-k most similar chunks from
the persisted Chroma collection, returning text + source metadata + a
similarity score for each result.
"""

from __future__ import annotations

import os
import sys
from dataclasses import dataclass

import chromadb
from sentence_transformers import SentenceTransformer

# Allow running this file directly (`python src/retriever.py`) as well as
# importing it as part of the `src` package.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.ingest import CHROMA_DIR, COLLECTION_NAME, EMBEDDING_MODEL_NAME


@dataclass
class RetrievedChunk:
    text: str
    source: str
    chunk_index: int
    score: float  # similarity score in [0, 1], higher = more relevant


class Retriever:
    """Wraps a persisted Chroma collection + embedding model for querying."""

    def __init__(
        self,
        persist_dir: str = CHROMA_DIR,
        collection_name: str = COLLECTION_NAME,
        model_name: str = EMBEDDING_MODEL_NAME,
    ):
        self.client = chromadb.PersistentClient(path=persist_dir)
        try:
            self.collection = self.client.get_collection(collection_name)
        except Exception as exc:
            raise RuntimeError(
                f"Could not open Chroma collection '{collection_name}' at "
                f"'{persist_dir}'. Have you run `python src/ingest.py` yet?"
            ) from exc
        self.model = SentenceTransformer(model_name)

    def retrieve(self, query: str, top_k: int = 4) -> list[RetrievedChunk]:
        """Return the top_k most relevant chunks for `query`."""
        query_embedding = self.model.encode([query], normalize_embeddings=True)[0]

        results = self.collection.query(
            query_embeddings=[query_embedding.tolist()],
            n_results=top_k,
            include=["documents", "metadatas", "distances"],
        )

        retrieved: list[RetrievedChunk] = []
        docs = results.get("documents", [[]])[0]
        metas = results.get("metadatas", [[]])[0]
        dists = results.get("distances", [[]])[0]

        for text, meta, dist in zip(docs, metas, dists):
            # Chroma's cosine "distance" is 1 - cosine_similarity, so convert
            # back into an intuitive similarity score in [0, 1].
            similarity = max(0.0, 1.0 - dist)
            retrieved.append(
                RetrievedChunk(
                    text=text,
                    source=meta.get("source", "unknown"),
                    chunk_index=meta.get("chunk_index", -1),
                    score=round(similarity, 4),
                )
            )
        return retrieved


if __name__ == "__main__":
    # Quick manual smoke test: `python -m src.retriever`
    retriever = Retriever()
    for q in [
        "How much paid time off do new employees get?",
        "What is AuroraOS?",
    ]:
        print(f"\nQuery: {q}")
        for r in retriever.retrieve(q, top_k=3):
            print(f"  [{r.score:.3f}] {r.source} (chunk {r.chunk_index}): {r.text[:100]!r}")
