# Aurora Robotics Document Q&A — a Retrieval-Augmented Generation (RAG) System

A fully working, **free-to-run** RAG pipeline: local embeddings, a local vector
store, a local generation model, and a citation-grounded chat UI — no paid
API key required. An optional adapter lets you swap in Anthropic's Claude API
for higher-quality answers if you have a key, but the whole system is
demoable out of the box with zero external accounts.

This project was built as a portfolio piece to demonstrate practical
LLM/GenAI engineering: document ingestion and chunking, embedding-based
semantic retrieval, prompt construction for grounded generation, a pluggable
generation-backend architecture, and a small retrieval-quality evaluation
harness — the core building blocks of a production RAG system.

## What is RAG, and why does it matter?

Large language models are powerful but have two structural weaknesses: they
only know what was in their training data (which goes stale and never
includes an organization's private documents), and they can "hallucinate"
plausible-sounding but false answers. **Retrieval-Augmented Generation**
addresses both problems by inserting a retrieval step before generation:

1. A user's question is embedded into a vector and compared against a vector
   index of an organization's own documents.
2. The most semantically relevant chunks of those documents are retrieved.
3. The LLM is asked to answer the question **using only those retrieved
   chunks** as context, and the chunks themselves are shown to the user as
   citations.

This grounds the model's answer in real, verifiable source material instead
of its parametric memory, and makes it possible to point at exactly which
document supports a given claim — which is the difference between "a chatbot
that guesses" and "a system you can actually trust for internal
documentation Q&A."

## Architecture

```
                     ┌─────────────────────────┐
  data/sample_docs/  │   1. INGESTION           │
  (.md / .txt / .pdf)│   src/ingest.py          │
        │            │  - load files            │
        └───────────▶│  - chunk (800 chars,     │
                      │    150 overlap, boundary-│
                      │    aware)                │
                      │  - embed (MiniLM-L6-v2)  │
                      │  - persist to Chroma     │
                      └────────────┬─────────────┘
                                   │
                                   ▼
                      data/chroma_db/  (local, on-disk vector store)
                                   │
  user question                    │
        │                          ▼
        │             ┌─────────────────────────┐
        └────────────▶│  2. RETRIEVAL            │
                      │   src/retriever.py       │
                      │  - embed the query        │
                      │  - top-k cosine search    │
                      └────────────┬─────────────┘
                                   │ retrieved chunks + similarity scores
                                   ▼
                      ┌─────────────────────────┐
                      │  3. GENERATION           │
                      │  src/generation_backend.py│
                      │  ┌──────────────────────┐ │
                      │  │ LocalHFBackend        │ │  <- default, free
                      │  │ (flan-t5-base, CPU)   │ │
                      │  ├──────────────────────┤ │
                      │  │ ClaudeBackend         │ │  <- optional, needs
                      │  │ (anthropic SDK)       │ │     ANTHROPIC_API_KEY
                      │  └──────────────────────┘ │
                      └────────────┬─────────────┘
                                   │
                                   ▼
                      ┌─────────────────────────┐
                      │  4. src/rag_pipeline.py  │
                      │  answer_question(query)  │
                      │  wires 2 + 3 together    │
                      └────────────┬─────────────┘
                                   │
                     ┌─────────────┴─────────────┐
                     ▼                            ▼
        app/gradio_app.py (chat UI       src/evaluate.py (retrieval
        + answer + cited sources)         quality harness -> reports/)
```

**Design choice: no LangChain.** Ingestion, chunking, and retrieval are
implemented directly on top of `sentence-transformers` + `chromadb`
(~150 lines total across `src/ingest.py` and `src/retriever.py`). For a
project this size, a hand-rolled pipeline is more transparent, has fewer
moving parts to debug, and is easier to explain end-to-end in an interview
than a framework's abstraction layers. The generation-backend adapter
(`src/generation_backend.py`) uses a plain strategy pattern (`GenerationBackend`
ABC with `LocalHFBackend` / `ClaudeBackend` implementations) instead of a
framework's provider abstraction for the same reason.

## Generation backends

The system defaults to a fully local, free generation path and can be
upgraded to Claude with one environment variable — no code changes needed.

| Backend | Class | Requires | Quality | Speed (CPU) |
|---|---|---|---|---|
| Local (default) | `LocalHFBackend` | nothing — runs out of the box | good for short, extractive answers | ~2-5s/answer |
| Claude (optional) | `ClaudeBackend` | `ANTHROPIC_API_KEY` | noticeably better reasoning & phrasing | API latency |

`src/generation_backend.py` defines both classes behind a common
`GenerationBackend.generate(question, context_chunks) -> str` interface.
`select_backend()` in that file picks `ClaudeBackend` automatically if
`ANTHROPIC_API_KEY` is set in the environment (or in a `.env` file), and
falls back to `LocalHFBackend` otherwise — including if `ClaudeBackend`
construction fails for any reason (e.g. an invalid key).

### Using the free local backend (default, no setup)

Nothing to do — this is what runs when you follow the setup steps below with
no `.env` file present. It uses `google/flan-t5-base` (~250M parameters, seq2seq,
~1GB download on first run) via `transformers`, entirely on CPU.

### Upgrading to Claude (optional)

1. Get an API key from the [Anthropic Console](https://console.anthropic.com/).
2. Copy the environment template and add your key:
   ```
   cp .env.example .env
   ```
   then edit `.env` so it contains:
   ```
   ANTHROPIC_API_KEY=sk-ant-...your-real-key...
   ```
3. Run the app or pipeline as normal — `select_backend()` will detect the key
   and use `ClaudeBackend` (model: `claude-3-5-haiku-20241022`) automatically.
   Nothing else changes; the same retriever, prompt template, and UI are used.

`.env` is git-ignored so a real key is never committed; only `.env.example`
(with an empty placeholder) is tracked.

## Sample corpus

Since the project needs to be self-contained and reproducible for anyone who
clones it, `data/sample_docs/` contains 9 realistic internal documents for a
fictional mid-sized robotics company, **Aurora Robotics Inc.** (maker of the
AuroraOS fleet-management platform and Scout-series warehouse robots):

- `company_overview.md` — company background, leadership, products, values
- `pto_leave_policy.md` — vacation/PTO, sick leave, parental leave
- `remote_work_policy.md` — hybrid schedule, remote work, work-from-abroad rules
- `security_policy.md` — passwords/MFA, device security, data classification
- `engineering_practices.md` — branching, code review, testing, release process
- `auroraos_product_overview.md` — AuroraOS technical architecture and capabilities
- `onboarding_guide.md` — new-hire onboarding timeline
- `expense_reimbursement_policy.md` — travel, meals, equipment reimbursement rules
- `customer_support_sla.md` — support tiers and severity response times

These are deliberately cross-referential (e.g. the onboarding guide points
back to the security policy and the company overview) so retrieval has to
actually distinguish between similar-sounding but distinct policies — a
realistic test of chunk-level semantic search.

## Sample interaction (real output from this repo, local backend, no API key)

```
$ python -m src.rag_pipeline
...
Q: Can employees work fully remote?
A (local-hf): Fully remote approval must be renewed annually.
Sources:
  - remote_work_policy.md (chunk 0, score=0.5177)
  - remote_work_policy.md (chunk 2, score=0.4298)
  - remote_work_policy.md (chunk 3, score=0.4197)
  - remote_work_policy.md (chunk 1, score=0.4082)

Q: What are the code review requirements for safety-critical code?
A (local-hf): two approvals, one of which must come from the Safety-Critical Systems team.
Sources:
  - engineering_practices.md (chunk 1, score=0.5449)
  - engineering_practices.md (chunk 2, score=0.3476)
  - company_overview.md (chunk 3, score=0.2967)
  - customer_support_sla.md (chunk 2, score=0.2918)
```

Both answers are correct and traceable to the exact source chunk. Retrieval
correctly pulled `remote_work_policy.md` and `engineering_practices.md` as
the top-scoring sources for each question, ahead of unrelated documents.

**Known limitation of the default backend:** `flan-t5-base` is a small
(~250M parameter) model, and on some questions it answers too tersely or
occasionally echoes a document heading instead of synthesizing a full
sentence (see `reports/eval_results.md` for the full 10-question sample,
including both the strong and the weaker answers). This is the expected
quality/cost trade-off of the free local path — retrieval quality (which
document/chunk gets surfaced) is unaffected, only the fluency of the final
generated sentence. Setting `ANTHROPIC_API_KEY` swaps in Claude for
noticeably better answer phrasing and reasoning without touching retrieval
at all, which is exactly why the generation step is isolated behind the
`GenerationBackend` interface.

## Retrieval evaluation

`src/evaluate.py` runs 10 hand-written test questions (each tagged with the
source document that should be retrieved) through the full pipeline and
reports hit-rate@k and Mean Reciprocal Rank. Full per-question results and
generated answers are in [`reports/eval_results.md`](reports/eval_results.md).

**Result from the actual run in this repo:**

- **Hit-rate@4: 10/10 = 100%** — the correct source document was retrieved
  in the top-4 chunks for every test question.
- **Mean Reciprocal Rank: 1.000** — the correct source was always ranked
  #1, not just present somewhere in the top-4.

Run it yourself with:
```
python src/evaluate.py
```

## Tech stack

| Layer | Technology | Why |
|---|---|---|
| Embeddings | `sentence-transformers` (`all-MiniLM-L6-v2`) | Fast, CPU-friendly, strong quality/size trade-off, no API key |
| Vector store | `chromadb` (local, persistent client) | Zero-config, no server/account, persists to disk |
| Generation (default) | `transformers` + `google/flan-t5-base` | CPU-friendly seq2seq model, good at short/extractive QA |
| Generation (optional) | `anthropic` SDK (Claude) | Pluggable upgrade path for higher-quality generation |
| Demo UI | `gradio` | Chat-style interface with minimal code, runs locally |
| Config | `python-dotenv` | Loads `ANTHROPIC_API_KEY` from `.env` if present |
| PDF ingestion | `pypdf` | Optional PDF support in `src/ingest.py` |

## Project structure

```
rag-document-qa/
├── app/
│   └── gradio_app.py           # chat UI: question -> answer + cited sources
├── data/
│   ├── sample_docs/            # 9 sample markdown documents (the corpus)
│   └── chroma_db/              # persisted vector store (generated, git-ignored)
├── reports/
│   └── eval_results.md         # retrieval evaluation output (generated)
├── src/
│   ├── ingest.py                # load -> chunk -> embed -> persist to Chroma
│   ├── retriever.py             # query embedding + top-k similarity search
│   ├── generation_backend.py    # LocalHFBackend / ClaudeBackend adapter pattern
│   ├── rag_pipeline.py          # answer_question(query): wires retriever + backend
│   └── evaluate.py              # retrieval-quality evaluation harness
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Setup and usage

Requires Python 3.10+. CPU-only; no GPU required.

```bash
# 1. Create and activate a virtual environment
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

# 2. Install dependencies (torch/transformers download can take a few minutes)
pip install -r requirements.txt

# 3. Build the vector store from the sample documents
python src/ingest.py

# 4. Ask questions from the command line
python -m src.rag_pipeline

# 5. Run the retrieval evaluation
python src/evaluate.py

# 6. Launch the chat UI
python app/gradio_app.py
# then open http://127.0.0.1:7860 in a browser
```

To add your own documents, drop `.txt`, `.md`, or `.pdf` files into
`data/sample_docs/` and re-run `python src/ingest.py` (it rebuilds the
collection from scratch each time, so this is safe to re-run at any time).

`data/chroma_db/` is git-ignored since it is fully regenerable from
`data/sample_docs/` via `python src/ingest.py` — there is no need to commit
a binary vector index to source control.

## Notes on this build

- Verified end-to-end on a CPU-only Windows machine using **only** the free
  local backend (no `ANTHROPIC_API_KEY` was set during development/testing) —
  ingestion, retrieval, generation, evaluation, and the Gradio demo app were
  all run and observed working before this README was written.
- A real bug was caught and fixed during development: the initial chunking
  implementation in `src/ingest.py` could get stuck advancing one character
  at a time when a paragraph break appeared very early in a chunk window
  (e.g. right after a short markdown list header), producing hundreds of
  near-duplicate micro-chunks for a single short document. The fix enforces
  a minimum chunk length before a paragraph/sentence boundary is allowed to
  snap `end` backward, guaranteeing real forward progress on every
  iteration. See the docstring in `chunk_text()` for details.
