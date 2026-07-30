from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class ParsedSection:
    text: str
    location: str
    page: int | None = None
    section_path: str | None = None


@dataclass(frozen=True)
class ParsedDocument:
    source_id: str
    title: str
    source_type: str
    sha256: str
    sections: tuple[ParsedSection, ...]
    metadata: dict[str, str] = field(default_factory=dict)
    extraction_notes: tuple[str, ...] = ()

    @property
    def content(self) -> str:
        return "\n\n".join(section.text for section in self.sections)


class ParserError(ValueError):
    pass


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(65536), b""):
            digest.update(block)
    return digest.hexdigest()


def create_document(
    path: Path, sections: list[ParsedSection], notes: list[str] | None = None
) -> ParsedDocument:
    if not sections:
        raise ParserError(f"추출 가능한 텍스트가 없습니다: {path.name}")
    digest = file_sha256(path)
    return ParsedDocument(
        source_id=digest[:16],
        title=path.stem,
        source_type=path.suffix.lower().lstrip("."),
        sha256=digest,
        sections=tuple(sections),
        metadata={"filename": path.name},
        extraction_notes=tuple(notes or ()),
    )
