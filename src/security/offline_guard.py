"""Guards that keep the running application inside the local machine."""

from __future__ import annotations

from urllib.parse import urlparse

from src.config import is_loopback_url


class OfflineViolation(ValueError):
    """Raised before a runtime component could contact a non-local endpoint."""


def require_local_endpoint(url: str) -> str:
    if not is_loopback_url(url):
        host = urlparse(url).hostname or "unknown host"
        raise OfflineViolation(f"운영 모드에서는 로컬 엔드포인트만 허용됩니다: {host}")
    return url.rstrip("/")


def reject_remote_llm_environment(env: dict[str, str]) -> None:
    """Fail closed if common hosted-LLM credentials reach the runtime process."""
    blocked = ("OPENAI_API_KEY", "ANTHROPIC_API_KEY", "GOOGLE_API_KEY")
    present = [name for name in blocked if env.get(name)]
    if present:
        raise OfflineViolation(
            "운영 모드에서 외부 LLM 자격 증명을 사용할 수 없습니다: " + ", ".join(present)
        )
