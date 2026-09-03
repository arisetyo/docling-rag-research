# Docling RAG research

## About

PR test

This is a CLI Python application to research on chunking in a RAG pipeline using [Docling](https://github.com/docling-project/docling).

Pipeline: PDF → Docling → `DoclingDocument` → `HybridChunker` → contextualized chunks → OpenAI embeddings (via LangChain) → PostgreSQL + pgvector.

See [docs/01-mvp.md](docs/01-mvp.md) for the full PRD and [docs/plans/01-mvp-plan.md](docs/plans/01-mvp-plan.md) for the implementation plan.

## Tech stack

- Python 3.12+
- [`uv`](https://docs.astral.sh/uv/#installation)
- [Docling](https://github.com/docling-project/docling) + `HybridChunker`
- `langchain-openai` (OpenAI embeddings)
- PostgreSQL + [pgvector](https://github.com/pgvector/pgvector)

## Installation

```bash
uv sync
cp .env.example .env   # fill in your values
```

Enable pgvector and create the schema on your Postgres instance:

```bash
psql "$DATABASE_URL" -f scripts/init_db.sql
```

## Usage

```bash
uv run python -m src.main samples/sample.pdf
uv run python -m src.main samples/sample.pdf --preview 5
uv run python -m src.main samples/sample.pdf --export chunks.json
```

## Environment variables

See `.env.example`. `EMBEDDING_MODEL` must match the embedding model used by Varuna so vectors are directly comparable.
