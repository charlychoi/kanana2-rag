# Data Ingestion Procedure

NotebookLM-style source inputs:
- File upload: PDF, DOCX, PPTX, HWPX, HWP, MD, TXT, CSV
- Folder import
- Paste text / paste URL converted to local snapshot only when online during preparation

Pipeline:
1. Save original file under `data/uploads/`.
2. Compute SHA256 and deduplicate.
3. Parse to normalized Markdown/text.
4. Chunk with ontology metadata.
5. Build FAISS index.
6. Build graph relations.
7. Mark source status as `ready`, `partial`, or `failed`.
