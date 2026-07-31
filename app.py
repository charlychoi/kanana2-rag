"""NotebookLM-inspired local source, search, and Kanana chat UI."""

from __future__ import annotations

import streamlit as st

from src.config import settings
from src.ingestion import SourceManager
from src.models import KananaRuntime
from src.parsers.base import ParserError
from src.retrieval import FaissStore

st.set_page_config(page_title="Kanana Local RAG", page_icon="📚", layout="wide")
settings.ensure_runtime_dirs()
library = SourceManager(
    settings.data_dir,
    FaissStore(settings.index_dir / "faiss", settings.embedding_model),
)
if library.list_sources() and not (settings.index_dir / "faiss" / "index.faiss").exists():
    with st.spinner("기존 소스를 FAISS 벡터 인덱스로 한 번 변환 중입니다…"):
        library.rebuild_vector_index()
runtime = KananaRuntime()
health = runtime.health_check()

if "selected_chunk" not in st.session_state:
    st.session_state.selected_chunk = None
if "chat" not in st.session_state:
    st.session_state.chat = []

left, center, right = st.columns([1.05, 1.8, 1.15], gap="large")

with left:
    st.title("Sources")
    uploads = st.file_uploader(
        "소스 추가",
        type=["pdf", "docx", "pptx", "txt", "md", "csv", "hwpx", "hwp"],
        accept_multiple_files=True,
        label_visibility="collapsed",
    )
    if uploads and st.button("업로드 및 인덱싱", use_container_width=True):
        for upload in uploads:
            try:
                library.import_upload(upload.name, upload.getvalue())
            except ParserError as error:
                st.error(f"{upload.name}: {error}")
        st.rerun()
    sources = library.list_sources()
    if not sources:
        st.info("문서를 추가하면 질문과 검색을 시작할 수 있습니다.")
    for source in sources:
        with st.container(border=True):
            st.markdown(f"**{source.title}**")
            st.caption(
                f"{source.source_type.upper()} · {source.chunk_count} chunks · {source.status}"
            )
            if st.button("삭제", key=f"delete-{source.source_id}"):
                library.delete_source(source.source_id)
                st.rerun()

with center:
    st.title("Kanana Notebook")
    state = "🟢 Offline · Kanana ready" if health.ready else "🔴 Kanana unavailable"
    st.caption(f"{state} · FAISS semantic search · Graph 준비 중")
    chat_tab, search_tab = st.tabs(["Chat", "Search"])
    with chat_tab:
        if not library.list_sources():
            st.info(
                "좌측 Sources에서 문서를 추가하세요. 답변은 반드시 추가된 문서를 근거로 만듭니다."
            )
        for message in st.session_state.chat:
            with st.chat_message(message["role"]):
                st.write(message["content"])
        if question := st.chat_input("문서에 대해 질문하세요"):
            st.session_state.chat.append({"role": "user", "content": question})
            with st.chat_message("user"):
                st.write(question)
            hits = library.search(question)
            with st.chat_message("assistant"):
                if not hits:
                    answer = "제공된 자료에서 확인되지 않습니다. 관련 소스를 추가하거나 질문을 바꿔주세요."
                elif not health.ready:
                    answer = health.message
                else:
                    context = "\n\n".join(
                        f"[{index}] {hit['title']} | {hit['location']}\n{hit['text']}"
                        for index, hit in enumerate(hits[:4], 1)
                    )
                    try:
                        answer = runtime.answer(question, context)
                    except RuntimeError as error:
                        answer = f"Kanana 실행 오류: {error}"
                st.write(answer)
                if hits:
                    st.caption(
                        "근거: "
                        + " · ".join(
                            f"[{index}] {hit['title']}" for index, hit in enumerate(hits[:4], 1)
                        )
                    )
            st.session_state.chat.append({"role": "assistant", "content": answer})
    with search_tab:
        query = st.text_input("의미·키워드 검색", placeholder="예: 출장비 영수증 제출 기한")
        if query:
            hits = library.search(query)
            if not hits:
                st.info("일치하는 소스가 없습니다.")
            for hit in hits:
                with st.container(border=True):
                    st.markdown(f"**{hit['title']}** · {hit['location']}")
                    st.caption(f"점수 {hit['score']} · {hit['reason']}")
                    st.write(hit["text"][:400])
                    if st.button("인용 보기", key=f"show-{hit['chunk_id']}"):
                        st.session_state.selected_chunk = hit

with right:
    st.title("Citation detail")
    st.caption(health.message)
    selected = st.session_state.selected_chunk
    if selected:
        st.markdown(f"**{selected['title']}**")
        st.caption(f"{selected['source_type'].upper()} · {selected['location']}")
        st.text_area("원문 청크", selected["text"], height=360, disabled=True)
    else:
        st.info("Search 결과의 ‘인용 보기’를 누르면 원문 청크가 표시됩니다.")
