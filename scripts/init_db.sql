-- Vector dimension (3072) matches EMBEDDING_MODEL=text-embedding-3-large.
-- Update the VECTOR(...) dimension below if EMBEDDING_MODEL changes.

CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS chunks (
    id BIGSERIAL PRIMARY KEY,
    document_name TEXT NOT NULL,
    chunk_index INTEGER NOT NULL,
    content TEXT NOT NULL,
    metadata JSONB,
    embedding VECTOR(3072)
);
