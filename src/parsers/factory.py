"""Parser dispatch. No parser sends document contents across the network."""

from __future__ import annotations

from pathlib import Path

from src.parsers.base import ParsedDocument, ParserError
from src.parsers.office import parse_docx, parse_pptx
from src.parsers.pdf import parse_pdf
from src.parsers.text import parse_hwpx, parse_text

SUPPORTED_SUFFIXES = {".pdf", ".txt", ".md", ".csv", ".docx", ".pptx", ".hwpx"}


def parse_document(path: str | Path) -> ParsedDocument:
    source = Path(path)
    if not source.is_file():
        raise ParserError(f"문서를 찾을 수 없습니다: {source}")
    suffix = source.suffix.lower()
    if suffix not in SUPPORTED_SUFFIXES:
        if suffix == ".hwp":
            raise ParserError(
                "바이너리 HWP는 현재 지원하지 않습니다. HWPX 또는 PDF로 변환 후 업로드하세요."
            )
        raise ParserError(f"지원하지 않는 파일 형식: {suffix or '(확장자 없음)'}")
    if suffix == ".pdf":
        return parse_pdf(source)
    if suffix in {".docx", ".pptx"}:
        return parse_docx(source) if suffix == ".docx" else parse_pptx(source)
    if suffix == ".hwpx":
        return parse_hwpx(source)
    return parse_text(source)
