"""Parser dispatch. No parser sends document contents across the network."""

from __future__ import annotations

from pathlib import Path

from src.parsers.base import ParsedDocument, ParserError
from src.parsers.kordoc import parse_document as parse_with_kordoc
from src.parsers.text import parse_text

SUPPORTED_SUFFIXES = {".pdf", ".txt", ".md", ".csv", ".docx", ".pptx", ".hwpx", ".hwp"}


def parse_document(path: str | Path) -> ParsedDocument:
    source = Path(path)
    if not source.is_file():
        raise ParserError(f"문서를 찾을 수 없습니다: {source}")
    suffix = source.suffix.lower()
    if suffix not in SUPPORTED_SUFFIXES:
        raise ParserError(f"지원하지 않는 파일 형식: {suffix or '(확장자 없음)'}")
    if suffix in {".pdf", ".docx", ".pptx", ".hwpx", ".hwp"}:
        return parse_with_kordoc(source)
    return parse_text(source)
