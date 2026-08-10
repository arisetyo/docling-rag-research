import argparse
import json
from pathlib import Path

from src.chunker import Chunk, chunk_document
from src.database import get_connection, insert_chunk
from src.document import convert, save
from src.embeddings import create_embedding


def _print_preview(chunk: Chunk, embedding: list[float] | None) -> None:
    """
    Print a preview of the chunk's content, page numbers, token count, and embedding dimensions.
    """
    print(f"\nChunk #{chunk.index + 1}")
    print("─" * 40)
    print(f"Page(s): {', '.join(str(p) for p in chunk.page_numbers) or 'n/a'}")
    print(f"Tokens: {chunk.token_count}")
    print()
    print(chunk.contextualized_text)
    if embedding is not None:
        print(f"\nEmbedding dimensions: {len(embedding)}")


def main() -> None:
    """
    Main function to convert a PDF document, chunk it, create embeddings for each chunk,
    and store the chunks and embeddings in a PostgreSQL database.
    """
    parser = argparse.ArgumentParser(description="Docling + HybridChunker RAG experiment")
    parser.add_argument("pdf_path", type=Path)
    parser.add_argument("--preview", type=int, default=0, metavar="N")
    parser.add_argument("--export", type=Path, default=None, metavar="PATH")
    args = parser.parse_args()

    doc = convert(args.pdf_path)
    doc_path = save(doc, "sample_output", args.pdf_path.stem)
    chunks = list(chunk_document(doc))

    print(f"\nDocument: {args.pdf_path.name}")
    print(f"Saved DoclingDocument to: {doc_path}")
    print(f"\nPages: {doc.num_pages()}")
    print(f"Chunks: {len(chunks)}")

    conn = get_connection()
    try:
        for i, chunk in enumerate(chunks):
            embedding = create_embedding(chunk.contextualized_text)
            insert_chunk(
                conn,
                document_name=args.pdf_path.name,
                chunk_index=chunk.index,
                content=chunk.contextualized_text,
                metadata={"page_numbers": chunk.page_numbers, "headings": chunk.headings},
                embedding=embedding,
            )
            if i < args.preview:
                _print_preview(chunk, embedding)
    finally:
        conn.close()

    if args.export:
        payload = {
            "document": args.pdf_path.name,
            "chunks": [
                {
                    "index": c.index,
                    "content": c.contextualized_text,
                    "metadata": {"page_numbers": c.page_numbers, "headings": c.headings},
                }
                for c in chunks
            ],
        }
        args.export.write_text(json.dumps(payload, indent=2))
        print(f"\nExported chunks to {args.export}")


if __name__ == "__main__":
    main()
