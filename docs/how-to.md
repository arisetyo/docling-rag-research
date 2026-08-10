# How-to: chunk a PDF, inspect the Docling document, save chunks to the DB

Prerequisites: `.env` filled in (`DATABASE_URL`, `OPENAI_API_KEY`, `EMBEDDING_MODEL`), schema created via `psql "$DATABASE_URL" -f scripts/init_db.sql`, `uv sync` run.

Note: the first PDF conversion downloads Docling's OCR/layout models and can take a couple of minutes; subsequent runs are fast.

## 1. Convert the PDF into a `DoclingDocument`

```bash
uv run python -c "
from src.document import convert
doc = convert('samples/sample.pdf')
print(doc.num_pages())
"
```

`convert()` (in [src/document.py](../src/document.py)) wraps `docling.document_converter.DocumentConverter`. The returned `DoclingDocument` preserves structure (headings, tables, provenance) — it is not flattened text.

## 2. Inspect the `DoclingDocument`

Useful things to check before chunking:

```bash
uv run python -c "
from src.document import convert
doc = convert('samples/sample.pdf')

print('pages:', doc.num_pages())
print('texts:', len(doc.texts))
print('tables:', len(doc.tables))

# first few text items with their page number
for item in doc.texts[:5]:
    page = item.prov[0].page_no if item.prov else None
    print(page, repr(item.text[:80]))
"
```

You can also export the whole structure to inspect headings/hierarchy:

```bash
uv run python -c "
from src.document import convert
doc = convert('samples/sample.pdf')
print(doc.export_to_markdown()[:2000])
"
```

## 3. Chunk it with `HybridChunker`

```bash
uv run python -c "
from src.document import convert
from src.chunker import chunk_document

doc = convert('samples/sample.pdf')
chunks = list(chunk_document(doc))

print(f'chunks: {len(chunks)}')
c = chunks[0]
print('tokens:', c.token_count)
print('pages:', c.page_numbers)
print('headings:', c.headings)
print('--- raw ---')
print(c.raw_text)
print('--- contextualized ---')
print(c.contextualized_text)
"
```

`chunk_document()` (in [src/chunker.py](../src/chunker.py)) uses `HybridChunker` with a `tiktoken`-backed `OpenAITokenizer`, so `token_count` matches what `EMBEDDING_MODEL` actually sees. Each `Chunk` exposes both `raw_text` and `contextualized_text` — only `contextualized_text` gets embedded.

## 4. Preview without touching the database

```bash
uv run python -m src.main samples/sample.pdf --preview 5
```

This still embeds and stores every chunk (see [src/main.py](../src/main.py)), but prints the first 5 for inspection.

## 5. Save chunks + embeddings to Postgres

```bash
uv run python -m src.main samples/sample.pdf
```

This runs the full pipeline: convert → save the `DoclingDocument` as JSON to `sample_output/<pdf_stem>.json` → chunk → embed each `contextualized_text` via `create_embedding()` ([src/embeddings.py](../src/embeddings.py)) → insert into the `chunks` table via `insert_chunk()` ([src/database.py](../src/database.py)).

Verify what got stored:

```bash
psql "$DATABASE_URL" -c "SELECT id, chunk_index, left(content, 60), metadata FROM chunks ORDER BY id DESC LIMIT 5;"
```

## 6. Export chunks to JSON (no DB, no embeddings)

```bash
uv run python -m src.main samples/sample.pdf --export chunks.json
```

Useful for diffing chunk boundaries without needing Postgres.
