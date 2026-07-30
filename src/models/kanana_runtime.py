"""Kanana-2 adapter for a local Ollama server.

The model artefact is downloaded during setup only. At runtime this adapter
accepts only a loopback Ollama endpoint and never uses hosted inference APIs.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any, Protocol

from src.config import Settings, settings
from src.security.offline_guard import (
    reject_remote_llm_environment,
    require_local_endpoint,
)

SYSTEM_PROMPT = """당신은 사내 문서 기반 업무지원 AI입니다.
제공된 문서 근거만 사용해 한국어로 답변하세요.
근거가 없으면 '제공된 자료에서 확인되지 않습니다.'라고 답하세요.
답변의 사실 문장 뒤에는 제공된 [n] 인용 번호를 붙이세요."""


class OllamaClient(Protocol):
    def list(self) -> Any: ...

    def chat(self, *, model: str, messages: list[dict[str, str]], stream: bool = False) -> Any: ...


@dataclass(frozen=True)
class ModelHealth:
    ready: bool
    model: str
    endpoint: str
    message: str


class KananaRuntime:
    def __init__(self, app_settings: Settings = settings, client: OllamaClient | None = None):
        self.settings = app_settings
        self.endpoint = require_local_endpoint(app_settings.ollama_base_url)
        if app_settings.offline_mode:
            reject_remote_llm_environment(dict(os.environ))
        self._client = client

    @property
    def client(self) -> OllamaClient:
        if self._client is None:
            try:
                from ollama import Client
            except ImportError as exc:
                raise RuntimeError(
                    "Ollama Python 패키지가 없습니다. pip install -e . 후 다시 시도하세요."
                ) from exc
            self._client = Client(host=self.endpoint)
        return self._client

    def health_check(self) -> ModelHealth:
        try:
            response = self.client.list()
            model_names = _model_names(response)
        except Exception as exc:  # noqa: BLE001 - health checks must report any local transport failure
            return ModelHealth(
                ready=False,
                model=self.settings.kanana_model,
                endpoint=self.endpoint,
                message=f"로컬 Ollama 서버에 연결할 수 없습니다: {exc}",
            )
        expected = self.settings.kanana_model
        if expected in model_names or f"{expected}:latest" in model_names:
            return ModelHealth(True, expected, self.endpoint, "Kanana 로컬 모델이 준비되었습니다.")
        return ModelHealth(
            False,
            expected,
            self.endpoint,
            f"'{expected}' 모델이 없습니다. docs/KANANA2_SETUP.md의 온라인 설치 단계를 실행하세요.",
        )

    def answer(self, question: str, context: str) -> str:
        health = self.health_check()
        if not health.ready:
            raise RuntimeError(health.message)
        response = self.client.chat(
            model=self.settings.kanana_model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"[문서 근거]\n{context}\n\n[질문]\n{question}"},
            ],
            stream=False,
        )
        return _response_text(response)


def _model_names(response: Any) -> set[str]:
    models = (
        response.get("models", [])
        if isinstance(response, dict)
        else getattr(response, "models", [])
    )
    names: set[str] = set()
    for model in models:
        name = (
            model.get("name")
            if isinstance(model, dict)
            else getattr(model, "model", None) or getattr(model, "name", None)
        )
        if name:
            names.add(name)
    return names


def _response_text(response: Any) -> str:
    if isinstance(response, dict):
        message = response.get("message", {})
        value = (
            message.get("content", "")
            if isinstance(message, dict)
            else getattr(message, "content", "")
        )
    else:
        message = getattr(response, "message", None)
        value = getattr(message, "content", "")
    value = value.strip()
    if not value:
        raise RuntimeError("Kanana-2가 빈 응답을 반환했습니다.")
    return value
