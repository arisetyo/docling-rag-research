# Graph Report - .  (2026-08-10)

## Corpus Check
- cluster-only mode — file stats not available

## Summary
- 27 nodes · 50 edges · 7 communities (5 shown, 2 thin omitted)
- Extraction: 86% EXTRACTED · 14% INFERRED · 0% AMBIGUOUS · INFERRED: 7 edges (avg confidence: 0.5)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- [[_COMMUNITY_Chunking|Chunking]]
- [[_COMMUNITY_Database|Database]]
- [[_COMMUNITY_Docling|Docling]]
- [[_COMMUNITY_Configuration|Configuration]]
- [[_COMMUNITY_Community 4|Community 4]]
- [[_COMMUNITY_Main app|Main app]]

## God Nodes (most connected - your core abstractions)
1. `DoclingDocument` - 8 edges
2. `chunk_document()` - 7 edges
3. `main()` - 7 edges
4. `Chunk` - 5 edges
5. `insert_chunk()` - 5 edges
6. `convert()` - 5 edges
7. `get_connection()` - 4 edges
8. `_build_chunker()` - 3 edges
9. `_page_numbers()` - 3 edges
10. `create_embedding()` - 3 edges

## Surprising Connections (you probably didn't know these)
- `Chunk` --uses--> `Chunk`  [INFERRED]
  src/main.py → src/chunker.py
- `HybridChunker` --uses--> `DoclingDocument`  [INFERRED]
  src/chunker.py → src/document.py
- `DoclingDocument` --uses--> `DoclingDocument`  [INFERRED]
  src/chunker.py → src/document.py
- `Chunk` --uses--> `DoclingDocument`  [INFERRED]
  src/chunker.py → src/document.py
- `DocChunk` --uses--> `DoclingDocument`  [INFERRED]
  src/chunker.py → src/document.py

## Import Cycles
- None detected.

## Communities (7 total, 2 thin omitted)

### Community 0 - "Chunking"
Cohesion: 0.43
Nodes (6): HybridChunker, _build_chunker(), Chunk, chunk_document(), _page_numbers(), DoclingDocument

### Community 1 - "Database"
Cohesion: 0.50
Nodes (4): Any, Connection, get_connection(), insert_chunk()

### Community 2 - "Docling"
Cohesion: 0.60
Nodes (4): DocChunk, Path, convert(), DoclingDocument

### Community 4 - "Community 4"
Cohesion: 0.67
Nodes (3): Chunk, main(), _print_preview()

## Knowledge Gaps
- **1 isolated node(s):** `Any`
  These have ≤1 connection - possible missing edges or undocumented components.
- **2 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `chunk_document()` connect `Chunking` to `Community 4`, `Main app`?**
  _High betweenness centrality (0.131) - this node is a cross-community bridge._
- **Why does `insert_chunk()` connect `Database` to `Community 4`, `Main app`?**
  _High betweenness centrality (0.110) - this node is a cross-community bridge._
- **Why does `DoclingDocument` connect `Docling` to `Chunking`?**
  _High betweenness centrality (0.104) - this node is a cross-community bridge._
- **Are the 6 inferred relationships involving `DoclingDocument` (e.g. with `DocChunk` and `HybridChunker`) actually correct?**
  _`DoclingDocument` has 6 INFERRED edges - model-reasoned connections that need verification._
- **Are the 2 inferred relationships involving `Chunk` (e.g. with `Chunk` and `DoclingDocument`) actually correct?**
  _`Chunk` has 2 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Any` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._