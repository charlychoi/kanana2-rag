"""Persistent local source library for the NotebookLM-style UI."""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from src.parsers import parse_document
from src.parsers.base import ParsedDocument


@dataclass(frozen=True)
class SourceRecord:
    source_id: str
    title: str
    filename: str
    source_type: str
    sha256: str
    status: str
    chunk_count: int
    created_at: str
    error: str = ""


class SourceManager:
    def __init__(self, data_dir: Path):
        self.data_dir = data_dir
        self.upload_dir = data_dir / "uploads"
        self.library_dir = data_dir / "library"
        self.registry_path = self.library_dir / "sources.json"
        self.chunks_path = self.library_dir / "chunks.json"
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        self.library_dir.mkdir(parents=True, exist_ok=True)

    def list_sources(self) -> list[SourceRecord]:
        return [SourceRecord(**item) for item in self._read_json(self.registry_path, [])]

    def import_upload(self, filename: str, content: bytes) -> SourceRecord:
        safe_name = Path(filename).name
        staged = self.upload_dir / f"{uuid4().hex}_{safe_name}"
        staged.write_bytes(content)
        try:
            document = parse_document(staged)
            existing = next(
                (item for item in self.list_sources() if item.sha256 == document.sha256), None
            )
            if existing:
                staged.unlink(missing_ok=True)
                return existing
            final_path = self.upload_dir / f"{document.source_id}_{safe_name}"
            staged.replace(final_path)
            record = SourceRecord(
                source_id=document.source_id,
                title=document.title,
                filename=safe_name,
                source_type=document.source_type,
                sha256=document.sha256,
                status="ready",
                chunk_count=len(self._chunks(document)),
                created_at=datetime.now(UTC).isoformat(),
            )
            self._save_source(record, document)
            return record
        except Exception:
            staged.unlink(missing_ok=True)
            raise

    def delete_source(self, source_id: str) -> None:
        sources = [item for item in self.list_sources() if item.source_id != source_id]
        self._write_json(self.registry_path, [asdict(item) for item in sources])
        chunks = [
            item for item in self._read_json(self.chunks_path, []) if item["source_id"] != source_id
        ]
        self._write_json(self.chunks_path, chunks)
        for path in self.upload_dir.glob(f"{source_id}_*"):
            path.unlink(missing_ok=True)

    def search(self, query: str, limit: int = 8) -> list[dict]:
        terms = set(_tokens(query))
        if not terms:
            return []
        results = []
        for item in self._read_json(self.chunks_path, []):
            text_terms = set(_tokens(item["text"]))
            overlap = len(terms & text_terms)
            if overlap:
                result = dict(item)
                result["score"] = round(overlap / len(terms), 3)
                result["reason"] = f"키워드 {overlap}개 일치"
                results.append(result)
        return sorted(results, key=lambda item: item["score"], reverse=True)[:limit]

    def _save_source(self, record: SourceRecord, document: ParsedDocument) -> None:
        sources = self.list_sources()
        self._write_json(self.registry_path, [asdict(item) for item in [record, *sources]])
        chunks = self._read_json(self.chunks_path, [])
        chunks.extend(self._chunks(document))
        self._write_json(self.chunks_path, chunks)

    @staticmethod
    def _chunks(document: ParsedDocument) -> list[dict]:
        chunks: list[dict] = []
        for section_index, section in enumerate(document.sections, start=1):
            for part_index, text in enumerate(_split_text(section.text), start=1):
                chunks.append(
                    {
                        "chunk_id": f"{document.source_id}-{section_index}-{part_index}",
                        "source_id": document.source_id,
                        "title": document.title,
                        "source_type": document.source_type,
                        "location": section.location,
                        "text": text,
                    }
                )
        return chunks

    @staticmethod
    def _read_json(path: Path, default):
        if not path.exists():
            return default
        return json.loads(path.read_text(encoding="utf-8"))

    @staticmethod
    def _write_json(path: Path, value) -> None:
        path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")


def _split_text(text: str, size: int = 900, overlap: int = 120) -> list[str]:
    value = re.sub(r"\s+", " ", text).strip()
    if not value:
        return []
    return [value[start : start + size] for start in range(0, len(value), size - overlap)]


def _tokens(text: str) -> list[str]:
    return [item.lower() for item in re.findall(r"[가-힣A-Za-z0-9_]{2,}", text)]
