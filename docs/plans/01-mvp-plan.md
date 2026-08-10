# MVP Implementation Plan

Reference: [01-mvp.md](../01-mvp.md)

## Confirmed decisions

- `EMBEDDING_MODEL=text-embedding-3-large` (from actual `.env`) → 3072-dim vectors.
- `OPENAI_ORGANIZATION` / `OPENAI_PROJECT_NAME` are present in `.env`; pass through to the OpenAI client when set, optional otherwise.
- Package management: `pyproject.toml` + `uv`, no `requirements.txt`.
- Postgres/pgvector: user provides `DATABASE_URL`; no docker-compose.
- `samples/sample.pdf`: added later by user, not a blocker.
- Tokenizer: `tiktoken`, via docling-core's OpenAI tokenizer wrapper, so `CHUNK_MAX_TOKENS` matches OpenAI's own token counts.
- Graphify: run once source code exists, to generate `graphify-out/graph.json`.

## Project layout

```text
pyproject.toml
.env.example
scripts/init_db.sql
samples/            (sample.pdf added later by user)
src/
  __init__.py
  config.py         # env loading via pydantic-settings / dotenv
  document.py        # Docling conversion -> DoclingDocument
  chunker.py         # HybridChunker + OpenAI tiktoken tokenizer
  embeddings.py       # create_embedding(text) -> vector, via langchain-openai
  database.py         # psycopg + pgvector storage
  main.py             # CLI entrypoint
```

## Dependencies (via `uv add`)

- `docling` — PDF → DoclingDocument conversion
- `docling-core` — HybridChunker, OpenAI tokenizer wrapper
- `tiktoken` — accurate OpenAI token counting
- `langchain-openai` — `OpenAIEmbeddings`
- `psycopg[binary]` + `pgvector` — Postgres storage with vector adapter
- `python-dotenv` — `.env` loading
- `pydantic-settings` — typed config object

## Module responsibilities

- **config.py**: single `Settings` object (pydantic `BaseSettings`) reading all env vars from the PRD section 4. No hardcoded values.
- **document.py**: `convert(pdf_path) -> DoclingDocument` using `docling.document_converter.DocumentConverter`.
- **chunker.py**: builds `HybridChunker` with an OpenAI-compatible tokenizer (tiktoken encoding for `EMBEDDING_MODEL`, `max_tokens=CHUNK_MAX_TOKENS`). Exposes a function returning, per chunk: raw text, contextualized text (via `chunker.contextualize`), and metadata (page numbers, headings) extracted from chunk `.meta`.
- **embeddings.py**: `create_embedding(text) -> list[float]` wrapping a single `OpenAIEmbeddings` instance, configured from `Settings` (api key, model, org/project if set). No multi-provider abstraction.
- **database.py**: thin psycopg wrapper — connect, ensure schema (or assume `scripts/init_db.sql` was run), insert chunk rows with `pgvector.psycopg` vector adapter registered.
- **main.py**: CLI (`argparse`) wiring the pipeline: convert → chunk → (preview | embed+store | export). Flags: positional `pdf_path`, `--preview N`, `--export path.json`.

## Chunk overlap

`CHUNK_OVERLAP_TOKENS` — HybridChunker doesn't natively expose token overlap between chunks (it merges/splits based on `max_tokens` and document structure). This env var is currently unused/reserved; documented as a no-op unless we later implement manual overlap. Will note in README/config docstring rather than silently ignoring.

## CLI output format

Matches PRD section 10 example: document name, page count, chunk count, then per-chunk preview (page, token count, contextualized content, embedding dims) when `--preview` is passed.

## Verification steps

1. `uv sync` — install deps.
2. Inspect installed `langchain_openai.OpenAIEmbeddings` and `docling_core` tokenizer API signatures directly (via Python introspection) before finalizing `embeddings.py`/`chunker.py`, since exact kwarg names vary by version.
3. Run `scripts/init_db.sql` against the user's `DATABASE_URL` manually (user-provided instance — not run automatically by the agent).
4. Smoke-test CLI once a sample PDF is available; until then, verify pipeline wiring with `--help` and static checks.

## Out of scope (per PRD)

GUI, web API, auth, retrieval, LLM generation, reranking, production error handling, cloud deployment, Varuna integration.
