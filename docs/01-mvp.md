# MVP PRD: Docling + HybridChunker RAG Experiment

## 1. Objective

Build a small standalone Python application to learn how **Docling** and **HybridChunker** work before integrating them into Varuna.

The application will implement:

```mermaid
flowchart TD
    A[PDF] --> B[Docling]
    B --> C[DoclingDocument]
    C --> D[HybridChunker]
    D --> E[Contextualized Chunks]
    E --> F[OpenAI Embeddings]
    F --> G[PostgreSQL + pgvector]
```

The embedding step should use the **same OpenAI embedding model used by Varuna**, so the experiment produces directly comparable vectors.

---

## 2. Scope

### In Scope

* PDF input from CLI
* Docling PDF conversion
* `HybridChunker`
* contextualized chunks
* OpenAI embeddings
* PostgreSQL + pgvector
* chunk metadata
* chunk preview
* optional JSON export

### Out of Scope

* GUI
* Web API
* authentication
* RAG retrieval
* LLM generation
* reranking
* production error handling
* cloud deployment
* Varuna integration

---

## 3. Project Structure

```text
docling-chunking-experiment/
├── src/
│   ├── main.py
│   ├── config.py
│   ├── document.py
│   ├── chunker.py
│   ├── embeddings.py
│   └── database.py
├── samples/
│   └── sample.pdf
├── scripts/
│   └── init_db.sql
├── .env
├── .env.example
├── requirements.txt
└── README.md
```

Keep the implementation intentionally simple.

---

## 4. Environment Variables

Use the following variables:

```env
OPENAI_ORGANIZATION=
OPENAI_PROJECT_NAME=
OPENAI_API_KEY=

EMBEDDING_MODEL=

DATABASE_URL=

CHUNK_MAX_TOKENS=512
CHUNK_OVERLAP_TOKENS=64
```

`EMBEDDING_MODEL` should be set to the same embedding model currently used by Varuna.

Do not hard-code credentials or model names.

---

# 5. Document Processing

Use Docling to convert the input PDF into a `DoclingDocument`.

Do **not** flatten the PDF into plain text before chunking.

The experiment should preserve Docling's structured representation so that its document hierarchy can be inspected.

---

# 6. Chunking

Use Docling's `HybridChunker`.

The chunker should produce chunks from the `DoclingDocument` rather than from extracted plain text.

Configure the chunker using:

```env
CHUNK_MAX_TOKENS=512
CHUNK_OVERLAP_TOKENS=64
```

Use a tokenizer appropriate for the selected embedding model.

The implementation should expose both:

* raw chunk content
* contextualized chunk content

where supported by Docling.

The contextualized content is what should normally be sent to the embedding model.

---

# 7. Embeddings

Use OpenAI embeddings through LangChain's Python implementation.

The purpose is to stay conceptually aligned with Varuna's current implementation:

```javascript
const MODEL_EMBEDDING = new OpenAIEmbeddings({
  openAIApiKey: process.env.OPENAI_API_KEY,
  model: process.env.EMBEDDING_MODEL,
})
```

The Python implementation should use the equivalent LangChain OpenAI embedding class.

Conceptually:

```mermaid
flowchart LR
    A[Contextualized Chunk] --> B[LangChain OpenAIEmbeddings]
    B --> C[OpenAI Embedding Model]
    C --> D[Vector]
```

Use:

```env
OPENAI_API_KEY=
EMBEDDING_MODEL=
```

and, where supported by the client:

```env
OPENAI_ORGANIZATION=
OPENAI_PROJECT_NAME=
```

The embedding function should be isolated in:

```text
src/embeddings.py
```

with a simple interface such as:

```text
create_embedding(text) → vector
```

Do not build a multi-provider embedding abstraction for this experiment.

---

# 8. Embedding Input

The experiment should make the distinction between these two values explicit:

```text
raw chunk
contextualized chunk
```

For example:

```text
Raw:

Metformin reduces hepatic gluconeogenesis...


Contextualized:

Type 2 Diabetes
> Pharmacological Treatment
> Biguanides
> Metformin

Metformin reduces hepatic gluconeogenesis...
```

The **contextualized chunk** should be used for generating the embedding.

Store the actual embedded text in the database so that the experiment can later verify exactly what was embedded.

---

# 9. PostgreSQL + pgvector

Use PostgreSQL with the pgvector extension.

Create one simple table:

```sql
CREATE TABLE chunks (
  id BIGSERIAL PRIMARY KEY,
  document_name TEXT NOT NULL,
  chunk_index INTEGER NOT NULL,
  content TEXT NOT NULL,
  metadata JSONB,
  embedding VECTOR(...)
);
```

The vector dimension must match the selected `EMBEDDING_MODEL`.

Store:

* document filename
* chunk index
* contextualized chunk content
* useful Docling metadata
* embedding vector

Do not introduce additional tables unless necessary.

---

# 10. CLI

Run the experiment with:

```bash
python -m src.main samples/sample.pdf
```

The application should:

1. Parse the PDF with Docling.
2. Create chunks using `HybridChunker`.
3. Display basic chunk statistics.
4. Generate an embedding for each chunk.
5. Store chunks and embeddings in PostgreSQL.

Support a preview option:

```bash
python -m src.main samples/sample.pdf --preview 5
```

Example output:

```text
Document: sample.pdf

Pages: 24
Chunks: 127

Chunk #1
────────────────────────────
Page: 1
Tokens: 438

<contextualized chunk>

Embedding dimensions: 1536
```

The exact embedding dimension should be determined from the selected model rather than hard-coded in the output.

---

# 11. JSON Export

Provide an optional export:

```bash
python -m src.main samples/sample.pdf --export chunks.json
```

The JSON should contain enough information to inspect the chunking result without accessing PostgreSQL.

For example:

```json
{
  "document": "sample.pdf",
  "chunks": [
    {
      "index": 0,
      "content": "...",
      "metadata": {}
    }
  ]
}
```

Do not include embeddings in the JSON export unless explicitly useful; vectors can make the file unnecessarily large.

---

# 12. Database Initialization

Provide:

```text
scripts/init_db.sql
```

which:

1. Enables pgvector.
2. Creates the `chunks` table.

The application should not require migrations or an ORM for this experiment.

A lightweight PostgreSQL driver is sufficient.

---

# 13. Learning Goals

The experiment should make it easy to answer:

1. What does Docling extract from a medical/scientific PDF?
2. How does `HybridChunker` determine chunk boundaries?
3. What does contextualization add?
4. How are headings represented?
5. How are tables represented?
6. What chunk sizes are actually produced?
7. What exact text is sent to OpenAI's embedding model?
8. What vector dimensions does the embedding model produce?
9. How do these chunks compare with Varuna's existing chunks?

---

# 14. Acceptance Criteria

* [ ] PDF can be processed from CLI.
* [ ] Docling produces a `DoclingDocument`.
* [ ] `HybridChunker` produces chunks.
* [ ] Chunk configuration is configurable.
* [ ] Raw and contextualized chunk content can be inspected.
* [ ] Contextualized chunks are embedded using OpenAI.
* [ ] The embedding model is controlled by `EMBEDDING_MODEL`.
* [ ] PostgreSQL/pgvector stores chunks and embeddings.
* [ ] Vector dimension matches the selected embedding model.
* [ ] Chunk metadata is stored.
* [ ] Chunks can be exported to JSON.
* [ ] Existing Varuna embedding model can be used without changing the experiment's code.
* [ ] README explains setup and execution.

---

# 15. Architecture

The final MVP architecture should remain deliberately simple:

```mermaid
flowchart TD
    A[PDF] --> B[Docling]
    B --> C[DoclingDocument]
    C --> D[HybridChunker]
    D --> E[Contextualized Chunk]
    E --> F[LangChain OpenAIEmbeddings]
    F --> G[OpenAI Embedding Model]
    G --> H[Vector]
    E --> I[PostgreSQL]
    H --> I
    I --> J[pgvector]
```

The key experimental variable is **the chunking process**.

Everything downstream should remain as close as practical to Varuna's current embedding approach.

> **The experiment should answer whether Docling + HybridChunker produces better RAG chunks than Varuna's current chunking approach when the downstream embedding process remains essentially the same.**
