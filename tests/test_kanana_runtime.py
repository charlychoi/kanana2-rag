from dataclasses import replace

import pytest

from src.config import Settings
from src.models.kanana_runtime import KananaRuntime
from src.security.offline_guard import OfflineViolation


class FakeOllama:
    def __init__(self, models):
        self.models = models
        self.calls = []

    def list(self):
        return {"models": [{"name": name} for name in self.models]}

    def chat(self, **kwargs):
        self.calls.append(kwargs)
        return {"message": {"content": "근거 기반 답변 [1]"}}


def local_settings():
    return replace(
        Settings.from_env(),
        offline_mode=False,
        ollama_base_url="http://127.0.0.1:11434",
        kanana_model="kanana2",
    )


def test_health_check_detects_local_kanana_alias():
    runtime = KananaRuntime(local_settings(), FakeOllama(["kanana2:latest"]))
    health = runtime.health_check()
    assert health.ready
    assert "Kanana" in health.message


def test_answer_uses_configured_kanana_model_and_context():
    fake = FakeOllama(["kanana2"])
    runtime = KananaRuntime(local_settings(), fake)
    assert runtime.answer("연차는?", "[1] 연차 규정") == "근거 기반 답변 [1]"
    assert fake.calls[0]["model"] == "kanana2"
    assert "[1] 연차 규정" in fake.calls[0]["messages"][1]["content"]


def test_runtime_refuses_remote_endpoint_even_when_not_offline():
    with pytest.raises(OfflineViolation):
        KananaRuntime(
            replace(local_settings(), ollama_base_url="https://example.com"), FakeOllama([])
        )
