from pathlib import Path

from docling.document_converter import DocumentConverter
from docling_core.types.doc.base import ImageRefMode
from docling_core.types.doc.document import DoclingDocument

_converter = DocumentConverter()


def convert(pdf_path: str | Path) -> DoclingDocument:
    result = _converter.convert(pdf_path)
    return result.document


def save(doc: DoclingDocument, output_dir: str | Path, name: str) -> Path:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / f"{name}.json"
    doc.save_as_json(path, image_mode=ImageRefMode.PLACEHOLDER)
    return path
