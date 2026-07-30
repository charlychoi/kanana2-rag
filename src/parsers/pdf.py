from __future__ import annotations

from pathlib import Path

from src.parsers.base import ParsedSection, ParserError, create_document


def parse_pdf(path: Path):
    try:
        import fitz
    except ImportError as exc:
        raise ParserError("PDF 지원을 위해 pymupdf를 설치하세요") from exc
    sections = []
    with fitz.open(path) as document:
        for page_number, page in enumerate(document, start=1):
            text = page.get_text().strip()
            if text:
                sections.append(
                    ParsedSection(text=text, location=f"page {page_number}", page=page_number)
                )
    return create_document(path, sections)
