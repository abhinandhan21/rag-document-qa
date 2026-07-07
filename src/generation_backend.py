"""
generation_backend.py
----------------------
Strategy/adapter pattern for the "generation" half of RAG: given a question
and a list of retrieved context chunks, produce a grounded natural-language
answer.

Two interchangeable backends implement the same `GenerationBackend`
interface:

  - LocalHFBackend: a small local Hugging Face seq2seq model
    (google/flan-t5-base by default). Runs entirely on CPU, no API key,
    no internet access after the model is first downloaded. This is the
    default backend so the whole project works out of the box for free.

  - ClaudeBackend: uses Anthropic's Claude API (via the official `anthropic`
    Python SDK) for higher-quality generation. Only used if the
    ANTHROPIC_API_KEY environment variable is set (e.g. via a .env file).
    This is a pluggable upgrade path, not a hard dependency.

Both backends build a similar "grounded RAG" prompt: the retrieved chunks are
given as numbered sources, and the model is instructed to answer using only
those sources and to say so if the answer isn't contained in them.
"""

from __future__ import annotations

import os
from abc import ABC, abstractmethod

from src.retriever import RetrievedChunk

# --------------------------------------------------------------------------
# Shared prompt construction
# --------------------------------------------------------------------------
SYSTEM_INSTRUCTIONS = (
    "You are a helpful assistant answering questions about Aurora Robotics "
    "using ONLY the information in the source excerpts below. If the answer "
    "is not contained in the sources, say you don't have enough information. "
    "Answer in a short, direct sentence."
)


def _format_sources(context_chunks: list[RetrievedChunk]) -> str:
    lines = []
    for i, chunk in enumerate(context_chunks, start=1):
        lines.append(f"[{i}] (source: {chunk.source})\n{chunk.text}")
    return "\n\n".join(lines)


def build_prompt(question: str, context_chunks: list[RetrievedChunk]) -> str:
    # Note: the numbered source list below is shown to the model mainly so it
    # has document provenance in context; the actual source/citation display
    # to the end user is handled separately by the caller (see the "Sources"
    # panel in app/gradio_app.py and the eval report), which lists each
    # chunk's source filename and similarity score directly. We deliberately
    # do NOT ask the (small, local) model to emit inline [n] citation markers
    # itself -- flan-t5-base is prone to just echoing a bare "[1]" instead of
    # answering when asked to combine citation formatting with an answer.
    sources_block = _format_sources(context_chunks)
    return (
        f"{SYSTEM_INSTRUCTIONS}\n\n"
        f"Sources:\n{sources_block}\n\n"
        f"Question: {question}\n"
        f"Answer:"
    )


# --------------------------------------------------------------------------
# Interface
# --------------------------------------------------------------------------
class GenerationBackend(ABC):
    """Common interface every generation backend must implement."""

    name: str = "base"

    @abstractmethod
    def generate(self, question: str, context_chunks: list[RetrievedChunk]) -> str:
        """Produce a grounded answer to `question` using `context_chunks`."""
        raise NotImplementedError


# --------------------------------------------------------------------------
# Default, free, local backend
# --------------------------------------------------------------------------
class LocalHFBackend(GenerationBackend):
    """
    Local, CPU-friendly generation using a small Hugging Face seq2seq model
    (default: google/flan-t5-base). No API key, no network calls at
    inference time (only the first run downloads model weights).
    """

    name = "local-hf"

    def __init__(self, model_name: str = "google/flan-t5-base", max_new_tokens: int = 200):
        from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

        self.model_name = model_name
        self.max_new_tokens = max_new_tokens
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForSeq2SeqLM.from_pretrained(model_name)

    def generate(self, question: str, context_chunks: list[RetrievedChunk]) -> str:
        prompt = build_prompt(question, context_chunks)

        inputs = self.tokenizer(
            prompt, return_tensors="pt", truncation=True, max_length=1024
        )
        outputs = self.model.generate(
            **inputs,
            max_new_tokens=self.max_new_tokens,
            num_beams=4,
            early_stopping=True,
        )
        answer = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        return answer.strip()


# --------------------------------------------------------------------------
# Optional, higher-quality backend via Anthropic's Claude API
# --------------------------------------------------------------------------
class ClaudeBackend(GenerationBackend):
    """
    Higher-quality generation using Anthropic's Claude API. Only
    instantiate this class if ANTHROPIC_API_KEY is set — see
    `select_backend()` below for the auto-selection logic.
    """

    name = "claude"

    def __init__(self, model: str = "claude-3-5-haiku-20241022", max_tokens: int = 400):
        import anthropic

        api_key = os.environ.get("ANTHROPIC_API_KEY")
        if not api_key:
            raise RuntimeError(
                "ClaudeBackend requires the ANTHROPIC_API_KEY environment "
                "variable to be set."
            )
        self.client = anthropic.Anthropic(api_key=api_key)
        self.model = model
        self.max_tokens = max_tokens

    def generate(self, question: str, context_chunks: list[RetrievedChunk]) -> str:
        prompt = build_prompt(question, context_chunks)
        response = self.client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            messages=[{"role": "user", "content": prompt}],
        )
        return response.content[0].text.strip()


# --------------------------------------------------------------------------
# Auto-selection
# --------------------------------------------------------------------------
def select_backend() -> GenerationBackend:
    """
    Auto-select the generation backend: use Claude if ANTHROPIC_API_KEY is
    present in the environment (e.g. loaded from a .env file), otherwise
    fall back to the free local Hugging Face model. This keeps the project
    fully functional with zero paid dependencies while allowing an easy
    quality upgrade for anyone who adds an API key.
    """
    if os.environ.get("ANTHROPIC_API_KEY"):
        try:
            return ClaudeBackend()
        except Exception as exc:
            print(f"[generation_backend] Falling back to LocalHFBackend: {exc}")
    return LocalHFBackend()
