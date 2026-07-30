import pytest

from src.security.offline_guard import (
    OfflineViolation,
    reject_remote_llm_environment,
    require_local_endpoint,
)


def test_local_endpoint_is_allowed():
    assert require_local_endpoint("http://localhost:11434/") == "http://localhost:11434"


def test_remote_endpoint_is_rejected():
    with pytest.raises(OfflineViolation):
        require_local_endpoint("https://api.example.com")


def test_hosted_llm_credentials_are_rejected():
    with pytest.raises(OfflineViolation):
        reject_remote_llm_environment({"OPENAI_API_KEY": "secret"})
