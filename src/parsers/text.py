from __future__ import annotations

import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree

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


def parse_hwpx(path: Path):
    """Extract HWPX XML locally while preserving the section order."""
    try:
        with zipfile.ZipFile(path) as archive:
            names = sorted(
                name
                for name in archive.namelist()
                if re.fullmatch(r"Contents/section\d+\.xml", name)
            )
            if not names:
                raise ParserError("HWPX Contents/section*.xml 항목을 찾지 못했습니다")
            sections = []
            for number, name in enumerate(names, start=1):
                root = ElementTree.fromstring(archive.read(name))
                text = _clean(" ".join(root.itertext()))
                if text:
                    sections.append(
                        ParsedSection(text=text, location=f"section {number}", section_path=name)
                    )
    except zipfile.BadZipFile as exc:
        raise ParserError(f"유효하지 않은 HWPX 파일입니다: {path.name}") from exc
    return create_document(path, sections, ["HWPX XML local extraction"])
