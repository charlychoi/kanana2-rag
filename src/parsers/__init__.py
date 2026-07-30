"""Local parsers that normalize supported office documents."""

from src.parsers.base import ParsedDocument, ParsedSection
from src.parsers.factory import parse_document

__all__ = ["ParsedDocument", "ParsedSection", "parse_document"]
