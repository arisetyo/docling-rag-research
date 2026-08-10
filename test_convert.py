"""
This script tests the conversion of a PDF document into a DoclingDocument, saves it, 
and prints out some basic information about the resulting document.

Run:
uv run python test_convert.py
"""

from src.document import convert, save

doc = convert('samples/sample.pdf')
path = save(doc, 'sample_output', 'sample')
print(f'Saved DoclingDocument to {path}')
print(f'Pages: {doc.num_pages()}')
print(f'Texts: {len(doc.texts)}')
print(f'Tables: {len(doc.tables)}')