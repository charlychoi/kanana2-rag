from __future__ import annotations

from pathlib import Path

from src.parsers.base import ParsedSection, ParserError, create_document


def parse_docx(path: Path):
    try:
        from docx import Document
    except ImportError as exc:
        raise ParserError("DOCX 지원을 위해 python-docx를 설치하세요") from exc
    document = Document(path)
    sections = [
        ParsedSection(text=paragraph.text.strip(), location=f"paragraph {number}")
        for number, paragraph in enumerate(document.paragraphs, start=1)
        if paragraph.text.strip()
    ]
    return create_document(path, sections)


def parse_pptx(path: Path):
    try:
        from pptx import Presentation
    except ImportError as exc:
        raise ParserError("PPTX 지원을 위해 python-pptx를 설치하세요") from exc
    presentation = Presentation(path)
    sections = []
    for number, slide in enumerate(presentation.slides, start=1):
        text = "\n".join(
            shape.text for shape in slide.shapes if getattr(shape, "has_text_frame", False)
        ).strip()
        if text:
            sections.append(ParsedSection(text=text, location=f"slide {number}", page=number))
    return create_document(path, sections)
