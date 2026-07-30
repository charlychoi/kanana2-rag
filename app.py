"""Initial browser UI for validating the local Kanana RAG runtime."""
from __future__ import annotations

import streamlit as st

from src.models import KananaRuntime


st.set_page_config(page_title="Kanana Local RAG", page_icon="📚", layout="wide")

st.title("📚 Kanana Local RAG")
st.caption("로컬 Ollama · Kanana 1.5 2.1B Q4_K_M · 운영 시 외부 API 차단")

runtime = KananaRuntime()
health = runtime.health_check()

with st.sidebar:
    st.header("런타임 상태")
    if health.ready:
        st.success("Kanana 준비됨")
    else:
        st.error("Kanana 준비 안 됨")
    st.code(f"Model: {health.model}\nEndpoint: {health.endpoint}")
    st.caption(health.message)
    st.divider()
    st.caption("문서 업로드·FAISS 검색은 다음 구현 단계에서 이 화면에 추가됩니다.")

st.info("현재는 로컬 Kanana 모델 연결을 검증하는 화면입니다. 답변은 아직 업로드 문서 검색 없이 생성됩니다.")

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

if question := st.chat_input("Kanana 로컬 모델에 테스트 질문을 입력하세요"):
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.write(question)
    with st.chat_message("assistant"):
        if not health.ready:
            response = health.message
        else:
            with st.spinner("로컬 Kanana가 답변 중입니다…"):
                try:
                    response = runtime.answer(question, "현재는 모델 연결 테스트 단계이며 검색된 문서는 없습니다.")
                except RuntimeError as error:
                    response = f"실행 오류: {error}"
        st.write(response)
    st.session_state.messages.append({"role": "assistant", "content": response})
