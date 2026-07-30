from src.config import Settings, is_loopback_url


def test_offline_mode_rejects_remote_ollama_endpoint(monkeypatch):
    monkeypatch.setenv("OFFLINE_MODE", "true")
    monkeypatch.setenv("OLLAMA_BASE_URL", "https://example.com")
    try:
        Settings.from_env()
    except ValueError as error:
        assert "local HTTP endpoint" in str(error)
    else:
        raise AssertionError("remote endpoint should be rejected")


def test_loopback_detection_is_strict():
    assert is_loopback_url("http://127.0.0.1:11434")
    assert is_loopback_url("http://localhost:11434")
    assert not is_loopback_url("https://localhost:11434")
    assert not is_loopback_url("http://ollama.example.com")
