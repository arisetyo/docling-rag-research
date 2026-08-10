from pathlib import Path

from docling.document_converter import DocumentConverter
from docling_core.types.doc.document import DoclingDocument

_converter = DocumentConverter()


def convert(pdf_path: str | Path) -> DoclingDocument:
    result = _converter.convert(pdf_path)
    return result.document
