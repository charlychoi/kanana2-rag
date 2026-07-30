# Charly RAG PoC PRD Bundle Summary

Generated: 2026-07-30 UTC

## 포함 파일
1. `offline-kanana2-notebooklm-prd/` — Codex용 오프라인 Mac RAG PRD 세트
2. `online-kanana2-notebooklm-prd/` — Claude Code용 온라인 RAG PRD 세트

## 설계 기준
- 기존 GitHub 1순위: `CharlyChoiStory/local-enterprise-rag-chatbot`
- 고도화 참고: `charlychoi/rag-notebooklm`의 LiteParse, FAISS, GraphRAG, 온톨로지 설계
- Kanana-2: Hugging Face API에서 `kakaocorp/kanana-1.5-2.1b-instruct-2505`, `kakaocorp/kanana-nano-2.1b-instruct` 모델 존재 확인
- 사용자 장비: MacBook Air M3 8GB 기준

## 핵심 판단
- 오프라인: FAISS + local parser + local Kanana-2 + Streamlit이 가장 안전한 첫 PoC
- 온라인: Qdrant + FastAPI/Next.js + worker + object storage가 운영형 PoC에 적합
- HWP/HWPX: HWPX 직접 zip+xml 추출 가능, HWP는 kordoc/LibreOffice 변환 fallback으로 명시
