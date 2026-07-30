import zipfile

import pytest

from src.parsers import parse_document
from src.parsers.base import ParserError


def test_markdown_is_normalized_with_stable_hash(tmp_path):
    source = tmp_path / "규정.md"
    source.write_text("# 휴가\n\n입사 1년 미만 연차 규정", encoding="utf-8")

    first = parse_document(source)
    second = parse_document(source)

    assert first.source_id == second.source_id
    assert first.source_type == "md"
    assert "연차" in first.content


def test_hwpx_xml_is_extracted_locally(tmp_path):
    source = tmp_path / "규정.hwpx"
    with zipfile.ZipFile(source, "w") as archive:
        archive.writestr("Contents/section0.xml", "<root><p>출장비 영수증은 7일 내 제출</p></root>")

    parsed = parse_document(source)

    assert parsed.source_type == "hwpx"
    assert parsed.sections[0].location == "section 1"
    assert "영수증" in parsed.content


def test_binary_hwp_has_clear_conversion_guidance(tmp_path):
    source = tmp_path / "legacy.hwp"
    source.write_bytes(b"not a HWP parser fixture")

    with pytest.raises(ParserError, match="HWPX 또는 PDF"):
        parse_document(source)
