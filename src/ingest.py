"""
ingest.py
---------
Loads documents from data/sample_docs/ (.txt, .md, .pdf), splits them into
overlapping chunks, embeds each chunk with a local sentence-transformers
model, and persists the resulting vectors + metadata into a local Chroma
collection on disk (data/chroma_db/).

This is a lightweight, dependency-minimal ingestion pipeline written by hand
(no LangChain) so the chunking and embedding logic is fully transparent and
easy to explain in an interview: read files -> chunk text -> embed -> upsert.

Run directly to (re)build the vector store:
    python src/ingest.py
"""

from __future__ import annotations

import glob
import os
from dataclasses import dataclass

import chromadb
from sentence_transformers import SentenceTransformer

# --------------------------------------------------------------------------
# Configuration
# --------------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS_DIR = os.path.join(BASE_DIR, "data", "sample_docs")
CHROMA_DIR = os.path.join(BASE_DIR, "data", "chroma_db")
COLLECTION_NAME = "aurora_docs"
EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"

CHUNK_SIZE = 800       # characters per chunk (~150-200 words)
CHUNK_OVERLAP = 150    # character overlap between consecutive chunks


@dataclass
class Chunk:
    doc_id: str          # source file name, e.g. "pto_leave_policy.md"
    chunk_index: int      # position of this chunk within the source doc
    text: str


# --------------------------------------------------------------------------
# Loading
# --------------------------------------------------------------------------
def load_documents(docs_dir: str = DOCS_DIR) -> dict[str, str]:
    """Load every .txt/.md/.pdf file in docs_dir into {filename: full_text}."""
    documents: dict[str, str] = {}

    for path in sorted(glob.glob(os.path.join(docs_dir, "*"))):
        filename = os.path.basename(path)
        ext = os.path.splitext(filename)[1].lower()

        if ext in (".txt", ".md"):
            with open(path, "r", encoding="utf-8") as f:
                documents[filename] = f.read()
        elif ext == ".pdf":
            documents[filename] = _load_pdf(path)
        else:
            continue  # skip unsupported file types

    return documents


def _load_pdf(path: str) -> str:
    """Extract raw text from a PDF file using pypdf."""
    from pypdf import PdfReader

    reader = PdfReader(path)
    return "\n".join(page.extract_text() or "" for page in reader.pages)


# --------------------------------------------------------------------------
# Chunking
# --------------------------------------------------------------------------
def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    """
    Split text into overlapping character-window chunks, breaking on
    paragraph/sentence boundaries where possible so chunks stay coherent.

    Boundary search only looks *after* a minimum chunk length (chunk_size // 2)
    so that an early paragraph break (e.g. right after a short list-item
    header) can't repeatedly snap `end` back to a point very close to
    `start`. Without that floor, the crawl only advances 1 character per
    iteration and produces hundreds of near-duplicate micro-chunks.
    """
    text = text.strip()
    if len(text) <= chunk_size:
        return [text] if text else []

    chunks: list[str] = []
    start = 0
    text_len = len(text)
    min_chunk = max(chunk_size // 2, 1)

    while start < text_len:
        end = min(start + chunk_size, text_len)

        # Try to break at a paragraph or sentence boundary near `end`, but
        # never before `start + min_chunk` so every chunk stays substantial.
        if end < text_len:
            search_from = start + min_chunk
            boundary = text.rfind("\n\n", search_from, end)
            if boundary == -1:
                boundary = text.rfind(". ", search_from, end)
            if boundary != -1:
                end = boundary + 1

        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)

        if end >= text_len:
            break

        next_start = end - overlap
        # Guarantee real forward progress even if the boundary search
        # produced a short chunk.
        start = next_start if next_start >= start + min_chunk // 2 else start + chunk_size

    return chunks


def build_chunks(documents: dict[str, str]) -> list[Chunk]:
    all_chunks: list[Chunk] = []
    for doc_id, text in documents.items():
        for idx, chunk_str in enumerate(chunk_text(text)):
            all_chunks.append(Chunk(doc_id=doc_id, chunk_index=idx, text=chunk_str))
    return all_chunks


# --------------------------------------------------------------------------
# Embedding + persistence
# --------------------------------------------------------------------------
def get_embedding_model() -> SentenceTransformer:
    return SentenceTransformer(EMBEDDING_MODEL_NAME)


def build_vector_store(
    chunks: list[Chunk],
    persist_dir: str = CHROMA_DIR,
    collection_name: str = COLLECTION_NAME,
    model: SentenceTransformer | None = None,
) -> chromadb.api.models.Collection.Collection:
    """Embed all chunks and (re)persist them into a local Chroma collection."""
    os.makedirs(persist_dir, exist_ok=True)
    client = chromadb.PersistentClient(path=persist_dir)

    # Start fresh each time ingest.py runs, so re-running is idempotent.
    try:
        client.delete_collection(collection_name)
    except Exception:
        pass
    collection = client.create_collection(
        name=collection_name, metadata={"hnsw:space": "cosine"}
    )

    if not chunks:
        return collection

    model = model or get_embedding_model()
    texts = [c.text for c in chunks]
    embeddings = model.encode(texts, show_progress_bar=True, normalize_embeddings=True)

    ids = [f"{c.doc_id}::chunk{c.chunk_index}" for c in chunks]
    metadatas = [{"source": c.doc_id, "chunk_index": c.chunk_index} for c in chunks]

    collection.add(
        ids=ids,
        embeddings=embeddings.tolist(),
        documents=texts,
        metadatas=metadatas,
    )
    return collection


def run_ingestion() -> None:
    print(f"Loading documents from: {DOCS_DIR}")
    documents = load_documents()
    print(f"Loaded {len(documents)} document(s): {list(documents.keys())}")

    chunks = build_chunks(documents)
    print(f"Split into {len(chunks)} chunk(s) "
          f"(chunk_size={CHUNK_SIZE}, overlap={CHUNK_OVERLAP})")

    print(f"Loading embedding model '{EMBEDDING_MODEL_NAME}' (CPU)...")
    model = get_embedding_model()

    print(f"Embedding chunks and writing to Chroma at: {CHROMA_DIR}")
    collection = build_vector_store(chunks, model=model)
    print(f"Done. Collection '{COLLECTION_NAME}' now has {collection.count()} vectors.")


if __name__ == "__main__":
    run_ingestion()
