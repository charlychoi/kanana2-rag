# Offline Kanana-2 NotebookLM-style Enterprise RAG PoC

> **대상 실행자:** Codex CLI  
> **목표:** `CharlyChoiStory/local-enterprise-rag-chatbot`을 1순위 베이스로 삼아, `charlychoi/rag-notebooklm`의 LiteParse·FAISS·GraphRAG·온톨로지 고도화 설계를 결합한 MacBook Air M3 8GB용 완전 오프라인 RAG PoC를 만든다.

## 한 줄 요약
회사 내부 문서를 외부 API로 보내지 않고, Mac 한 대에서 HWP/HWPX/PDF/DOCX/PPTX/MD/TXT를 NotebookLM처럼 업로드·정리·질문·인용 답변할 수 있는 로컬 RAG 데모.

## 기준 repo
- 1순위 베이스: `https://github.com/CharlyChoiStory/local-enterprise-rag-chatbot`
- 고도화 참고: `https://github.com/charlychoi/rag-notebooklm`
- 참고 요소: LiteParse, FAISS, GraphRAG, policy ontology, NotebookLM형 source UX

## 권장 스택
| 영역 | 선택 | 이유 |
|---|---|---|
| UI | Streamlit 우선, 이후 Next.js 선택 | 빠른 PoC와 NotebookLM형 레이아웃 구현 용이 |
| LLM | Kanana-2 계열: `kakaocorp/kanana-1.5-2.1b-instruct-2505` 또는 `kakaocorp/kanana-nano-2.1b-instruct` | 한국어, M3 8GB에서 2B급 양자화/MLX 또는 llama.cpp 실험 가능 |
| 실행 런타임 | Ollama 우선, 실패 시 llama.cpp/MLX | 비개발자 설치 설명이 쉬움 |
| Embedding | `BAAI/bge-m3` 또는 `intfloat/multilingual-e5-small` 로컬 | 한국어/다국어 문서 검색 안정성 |
| Vector | FAISS 로컬 persistent index | 오프라인·가벼움·repo 3순위 설계 반영 |
| GraphRAG | NetworkX + entity/section graph MVP | 무거운 GraphRAG 프레임워크 대신 Mac 8GB 적합 |
| Parser | LiteParse-style + PyMuPDF/pdfplumber + python-docx + python-pptx + markdown + `kordoc`/`hwpx` fallback | 한국 문서 처리 포함 |
| HWP/HWPX | HWPX: zip+xml 직접 추출 또는 `kordoc`; HWP: `kordoc` 또는 LibreOffice/외부 변환 fallback | HWP는 바이너리 제약이 커서 단계별 fallback 필요 |

## Codex 실행 원칙
1. 먼저 기존 repo를 클론하고 실행 가능한 최소 상태를 확인한다.
2. `.env`와 원문 문서, index cache는 절대 커밋하지 않는다.
3. 작은 단위로 테스트를 먼저 추가하고 구현한다.
4. Mac M3 8GB 기준으로 메모리 초과 시 Kanana nano/2.1B, small embedding, chunk batch size 축소 순으로 낮춘다.
