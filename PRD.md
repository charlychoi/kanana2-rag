# Offline Kanana-2 Enterprise RAG Implementation Plan

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.  
> **For Codex:** Execute in the target git repository with `codex exec --full-auto` or task-by-task prompts.

**Goal:** Build a fully local, offline NotebookLM-style enterprise document RAG PoC for MacBook Air M3 8GB using Kanana-2.

**Architecture:** Document sources are imported NotebookLM-style, normalized into Markdown/text, chunked with ontology metadata, indexed in FAISS, optionally linked into a lightweight GraphRAG graph, and answered by local Kanana-2 with citation-first UI. All processing remains on the Mac.

**Tech Stack:** Python 3.11+, Streamlit, FAISS, sentence-transformers, transformers/llama.cpp/Ollama, LiteParse-style parsers, PyMuPDF, python-docx, python-pptx, NetworkX, pytest.

---

## Product Requirements

### P0 핵심 기능
- NotebookLM처럼 `Sources` 패널에서 문서 추가/삭제/상태 확인
- 지원 입력: PDF, MD, TXT, DOCX, PPTX, CSV, HWPX, HWP fallback
- 문서별 title/source_id/hash/page/section metadata 저장
- 한국어 질의응답, 답변 내 인용 번호 표시
- 인용 클릭 시 원문 chunk/source card 표시
- 오프라인 모드: 외부 LLM/API 호출 금지
- Kanana-2 설치/구동 안내 및 health check

### P1 고도화
- LiteParse 우선 + PyMuPDF fallback 파서
- FAISS vector index persistent 저장
- 온톨로지 분류: 인사/총무/보안/회계/교육/계약/지원사업/기타
- GraphRAG-lite: 문서, 조항, 부서, 용어, 사람/조직 entity graph
- 질의 domain classifier → same-domain retrieval boost
- 검색 UI: 키워드/의미검색/그래프관련문서 탭

### P2 데모 품질
- 샘플 한국어 규정 문서 5개 포함
- 8개 smoke questions 자동 검증
- UI에 `Offline: ON`, `Model: Kanana-2`, `Index: FAISS`, `Graph: enabled` 표시
- hallucination 방지: 근거 없으면 “자료에서 확인되지 않습니다”

## Non-goals
- 기업 SSO/권한관리/멀티테넌시
- 실시간 Google Drive/Notion OAuth sync
- 완전한 상용 GraphRAG 대규모 파이프라인
- HWP 100% 보장. HWP는 변환/추출 fallback과 사용자 안내까지가 PoC 범위

## File Structure
```text
local-enterprise-rag-chatbot/
  app.py
  pyproject.toml
  .env.example
  data/samples/
  data/uploads/.gitkeep
  indexes/faiss/.gitkeep
  src/
    config.py
    models/kanana_runtime.py
    parsers/{base.py,pdf_parser.py,office_parser.py,hwp_parser.py,markdown_parser.py}
    ingestion/{source_manager.py,chunker.py,ontology.py}
    retrieval/{faiss_store.py,graph_store.py,hybrid_retriever.py}
    rag/{prompt.py,answerer.py,citations.py}
    ui/{source_panel.py,chat_panel.py,search_panel.py}
  tests/
    test_hwp_parser.py
    test_chunk_metadata.py
    test_ontology.py
    test_faiss_retrieval.py
    test_offline_guard.py
    test_smoke_questions.py
```

## Task Plan for Codex

### Task 1: Baseline repo verification
**Objective:** Clone base repo and record current run/test state.  
**Commands:**
```bash
git clone https://github.com/CharlyChoiStory/local-enterprise-rag-chatbot.git
cd local-enterprise-rag-chatbot
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -U pip
pip install -r requirements.txt || true
python -m pytest -q || true
```
**Expected:** Existing limitations recorded in `docs/BASELINE_STATUS.md`.

### Task 2: Convert dependency management to `pyproject.toml`
**Objective:** Make Mac setup reproducible.  
**Dependencies:**
```toml
[project]
dependencies = [
  "streamlit", "faiss-cpu", "sentence-transformers", "transformers", "accelerate",
  "pymupdf", "pdfplumber", "python-docx", "python-pptx", "markdown", "beautifulsoup4",
  "networkx", "pydantic", "pandas", "numpy", "pytest"
]
```
**Verification:** `pip install -e . && pytest -q`.

### Task 3: Add parser protocol and normalized document model
**Objective:** Every parser returns the same `ParsedDocument`.  
**Create:** `src/parsers/base.py` with fields `source_id,title,content,source_type,pages,metadata,extraction_notes`.  
**Test:** PDF/MD/TXT sample parsing returns non-empty content and stable hash.

### Task 4: Add HWPX/HWP parser fallback
**Objective:** Korean office documents are accepted.  
**Implementation notes:**
- HWPX: unzip, parse `Contents/section*.xml`, strip XML tags, preserve paragraph order.
- HWP: try `kordoc` CLI/library if installed; then LibreOffice conversion; then clear “unsupported binary HWP” user message.
**Test:** Include tiny synthetic HWPX fixture made from XML zip; assert Korean text extraction.

### Task 5: Add NotebookLM-style source manager
**Objective:** Upload/import/delete/reindex sources by source card.  
**Create:** `src/ingestion/source_manager.py`.  
**Store:** `data/library/sources.jsonl`, `data/uploads/`, `data/parsed/`.  
**Verification:** Same file uploaded twice is deduplicated by SHA256.

### Task 6: Ontology metadata chunker
**Objective:** Chunk with Korean policy metadata.  
**Fields:** `chunk_id, source_id, title, page, section_path, article_no, domain, owner_department, confidentiality, keywords`.  
**Domains:** HR, finance, security, education, contract, project, welfare, other.  
**Verification:** Smoke questions classify to expected domains.

### Task 7: FAISS local index
**Objective:** Replace/augment Chroma with FAISS persistent local index.  
**Model:** default `BAAI/bge-m3`; low-memory option `intfloat/multilingual-e5-small`.  
**Verification:** `pytest tests/test_faiss_retrieval.py -q` retrieves known chunk in top-3.

### Task 8: GraphRAG-lite
**Objective:** Add a lightweight graph over document/chunk/domain/entity relations.  
**Use:** NetworkX persisted as `indexes/graph/graph.json`.  
**Retrieval:** vector top-k → expand neighbor chunks by same article/domain/entity.  
**Verification:** Query about a department retrieves both rule and related procedure chunks.

### Task 9: Kanana-2 runtime adapter
**Objective:** Local answer generation via Kanana-2.  
**Adapters:**
1. Ollama OpenAI-compatible endpoint, recommended for demo.
2. transformers local model, optional.
3. llama.cpp/MLX command adapter, optional.
**Health check:** `src/models/kanana_runtime.py::check_model_ready()`.
**Install guide:** include exact commands but allow model name override.

### Task 10: Offline guard
**Objective:** Prevent accidental external API calls.  
**Implementation:** config `OFFLINE_MODE=true`, deny `OPENAI_API_KEY` use, block unknown HTTP LLM endpoints unless localhost.  
**Verification:** Test monkeypatches external URL and expects refusal.

### Task 11: NotebookLM-inspired UI
**Objective:** Left source list, center chat/search, right source/citation detail.  
**UI requirements:**
- Add source button
- Source cards with type/status/chunk count
- Chat with citation pills
- Search tab with retrieved chunks and graph expansion reason
- Notebook guide/summary panel

### Task 12: Smoke test and demo script
**Objective:** Codex leaves runnable evidence.  
**Commands:**
```bash
pytest -q
streamlit run app.py --server.port 8501
python scripts/smoke_questions.py
```
**Acceptance:** 8 representative Korean questions produce answers with citations; UI loads at `http://localhost:8501`.

## Kanana-2 install notes for Mac M3 8GB

Recommended first path:
```bash
brew install ollama
ollama serve
# If an Ollama Modelfile/GGUF is available, create a local alias:
ollama create kanana2 -f Modelfile
ollama run kanana2
```

Fallback developer path:
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install transformers accelerate torch sentencepiece
python scripts/check_kanana_transformers.py --model kakaocorp/kanana-1.5-2.1b-instruct-2505
```

If memory pressure occurs:
1. Use `kakaocorp/kanana-nano-2.1b-instruct` or smaller quantized GGUF.
2. Reduce context window and retrieved chunks.
3. Use smaller embedding model.
4. Disable GraphRAG expansion.

## Acceptance Criteria
- New Mac setup guide works from fresh clone.
- HWPX fixture extraction passes.
- At least PDF/DOCX/MD/HWPX sample files index successfully.
- FAISS retrieval test passes.
- Offline guard test passes.
- Kanana runtime health check either passes or reports clear installation action.
- Streamlit UI shows NotebookLM-style source and citation workflow.
