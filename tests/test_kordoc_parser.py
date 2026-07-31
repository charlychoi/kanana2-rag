from docx import Document

from src.parsers import parse_document
from src.parsers.kordoc import compare_documents, fill_form, markdown_to_hwpx


def test_kordoc_parses_docx_to_markdown(tmp_path):
    source = tmp_path / "출장규정.docx"
    document = Document()
    document.add_heading("출장 규정", level=1)
    document.add_paragraph("출장비 영수증은 7일 이내 제출합니다.")
    document.save(source)

    parsed = parse_document(source)

    assert "영수증" in parsed.content
    assert "kordoc parse(buffer)" in parsed.extraction_notes[0]


def test_kordoc_markdown_to_hwpx_and_back(tmp_path):
    source = tmp_path / "generated.hwpx"
    source.write_bytes(markdown_to_hwpx("# 교육 규정\n\n교육 신청은 인사팀에 제출합니다."))

    parsed = parse_document(source)

    assert "교육 신청" in parsed.content


def test_kordoc_compare_detects_document_change():
    before = markdown_to_hwpx("# 출장\n\n영수증 제출 기한은 7일입니다.")
    after = markdown_to_hwpx("# 출장\n\n영수증 제출 기한은 14일입니다.")

    result = compare_documents(before, after)

    assert sum(result["stats"][key] for key in ("added", "removed", "modified")) >= 1


def test_kordoc_fill_form_api_returns_a_structured_result():
    source = markdown_to_hwpx("| 성명 | |\n|---|---|\n| 전화번호 | |")

    result = fill_form(source, {"성명": "홍길동"})

    assert result["format"] == "markdown"
    assert "fill" in result
