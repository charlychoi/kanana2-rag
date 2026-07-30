"""Application settings and explicit setup/runtime mode boundaries."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlparse

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def _as_bool(value: str | bool | None, default: bool) -> bool:
    if value is None:
        return default
    if isinstance(value, bool):
        return value
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _path(value: str | None, default: str) -> Path:
    path = Path(value or default)
    return path if path.is_absolute() else PROJECT_ROOT / path


def is_loopback_url(url: str) -> bool:
    """True only for an HTTP service running on this Mac."""
    parsed = urlparse(url)
    return parsed.scheme == "http" and parsed.hostname in {"127.0.0.1", "localhost", "::1"}


@dataclass(frozen=True)
class Settings:
    offline_mode: bool
    ollama_base_url: str
    kanana_model: str
    kanana_hf_model: str
    embedding_model: str
    data_dir: Path
    index_dir: Path
    top_k: int
    chunk_size: int
    chunk_overlap: int

    @classmethod
    def from_env(cls) -> Settings:
        settings = cls(
            offline_mode=_as_bool(os.getenv("OFFLINE_MODE"), True),
            ollama_base_url=os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434"),
            kanana_model=os.getenv("KANANA_MODEL", "kanana2"),
            kanana_hf_model=os.getenv("KANANA_HF_MODEL", "kakaocorp/kanana-1.5-2.1b-instruct-2505"),
            embedding_model=os.getenv("EMBEDDING_MODEL", "intfloat/multilingual-e5-small"),
            data_dir=_path(os.getenv("DATA_DIR"), "data"),
            index_dir=_path(os.getenv("INDEX_DIR"), "indexes"),
            top_k=int(os.getenv("TOP_K", "5")),
            chunk_size=int(os.getenv("CHUNK_SIZE", "900")),
            chunk_overlap=int(os.getenv("CHUNK_OVERLAP", "120")),
        )
        settings.validate()
        return settings

    def validate(self) -> None:
        if self.offline_mode and not is_loopback_url(self.ollama_base_url):
            raise ValueError(
                "OFFLINE_MODE=true requires OLLAMA_BASE_URL to be a local HTTP endpoint"
            )
        if self.chunk_overlap >= self.chunk_size:
            raise ValueError("CHUNK_OVERLAP must be smaller than CHUNK_SIZE")
        if self.top_k < 1:
            raise ValueError("TOP_K must be at least 1")

    def ensure_runtime_dirs(self) -> None:
        for directory in (
            self.data_dir / "uploads",
            self.data_dir / "library",
            self.data_dir / "parsed",
            self.index_dir / "faiss",
            self.index_dir / "graph",
        ):
            directory.mkdir(parents=True, exist_ok=True)


settings = Settings.from_env()
