from dataclasses import dataclass
from typing import Iterator

import tiktoken
from docling_core.transforms.chunker.doc_chunk import DocChunk
from docling_core.transforms.chunker.hybrid_chunker import HybridChunker
from docling_core.transforms.chunker.tokenizer.openai import OpenAITokenizer
from docling_core.types.doc.document import DoclingDocument

from src.config import settings


@dataclass
class Chunk:
    """A data class representing a chunk of text extracted from a document."""
    index: int
    raw_text: str
    contextualized_text: str
    token_count: int
    page_numbers: list[int]
    headings: list[str]


def _build_chunker() -> HybridChunker:
    """Build and return a HybridChunker instance configured with an OpenAITokenizer."""
    encoding = tiktoken.encoding_for_model(settings.embedding_model)
    tokenizer = OpenAITokenizer(tokenizer=encoding, max_tokens=settings.chunk_max_tokens)
    return HybridChunker(tokenizer=tokenizer, merge_peers=True)


def _page_numbers(chunk: DocChunk) -> list[int]:
    """Extract and return a sorted list of unique page numbers from the given chunk."""
    pages = {prov.page_no for item in chunk.meta.doc_items for prov in item.prov}
    return sorted(pages)


def chunk_document(doc: DoclingDocument) -> Iterator[Chunk]:
    """
    Chunk the given DoclingDocument into smaller pieces, contextualize each chunk,
    and yield Chunk instances containing relevant information.
    """
    chunker = _build_chunker()
    for i, chunk in enumerate(chunker.chunk(dl_doc=doc)):
        contextualized = chunker.contextualize(chunk=chunk)
        yield Chunk(
            index=i,
            raw_text=chunk.text,
            contextualized_text=contextualized,
            token_count=chunker.tokenizer.count_tokens(contextualized),
            page_numbers=_page_numbers(chunk),
            headings=chunk.meta.headings or [],
        )
