from pathlib import Path

from docling.document_converter import DocumentConverter
from docling_core.types.doc.base import ImageRefMode
from docling_core.types.doc.document import DoclingDocument

_converter = DocumentConverter()


def convert(pdf_path: str | Path) -> DoclingDocument:
    """Convert a PDF document to a DoclingDocument using the DocumentConverter."""
    result = _converter.convert(pdf_path)
    return result.document


def save(doc: DoclingDocument, output_dir: str | Path, name: str) -> Path:
    """Save a DoclingDocument as a JSON file in the specified output directory."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / f"{name}.json"
    doc.save_as_json(path, image_mode=ImageRefMode.PLACEHOLDER)
    return path
