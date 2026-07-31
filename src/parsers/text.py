from __future__ import annotations

import re
from pathlib import Path

from charset_normalizer import from_bytes

from src.parsers.base import ParsedSection, ParserError, create_document


def _clean(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


def parse_text(path: Path):
    decoded = from_bytes(path.read_bytes()).best()
    if decoded is None:
        raise ParserError(f"텍스트 인코딩을 판별할 수 없습니다: {path.name}")
    paragraphs = [_clean(item) for item in re.split(r"\n\s*\n", str(decoded))]
    sections = [
        ParsedSection(text=text, location=f"paragraph {index}")
        for index, text in enumerate(paragraphs, start=1)
        if text
    ]
    return create_document(path, sections)

