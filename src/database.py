import json
from typing import Any

import psycopg
from pgvector.psycopg import register_vector

from src.config import settings


def get_connection() -> psycopg.Connection:
    conn = psycopg.connect(settings.database_url)
    register_vector(conn)
    return conn


def insert_chunk(
    conn: psycopg.Connection,
    document_name: str,
    chunk_index: int,
    content: str,
    metadata: dict[str, Any],
    embedding: list[float],
) -> None:
    """Insert a chunk into the PostgreSQL database."""
    with conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO chunks (document_name, chunk_index, content, metadata, embedding)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (document_name, chunk_index, content, json.dumps(metadata), embedding),
        )
    conn.commit()
