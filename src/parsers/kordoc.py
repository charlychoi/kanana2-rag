"""Standard Korean office-document parser backed by Node.js kordoc."""
from __future__ import annotations

import base64
import json
import subprocess
from pathlib import Path
from typing import Any

from src.parsers.base import ParsedSection, ParserError, create_document

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BRIDGE_PATH = PROJECT_ROOT / "scripts" / "kordoc_bridge.mjs"


def invoke(operation: str, payload: dict[str, Any]) -> dict[str, Any]:
    request = json.dumps({"operation": operation, **payload}, ensure_ascii=False)
    try:
        completed = subprocess.run(
            ["node", str(BRIDGE_PATH)],
            input=request,
            text=True,
            capture_output=True,
            cwd=PROJECT_ROOT,
            timeout=90,
            check=False,
        )
    except FileNotFoundError as exc:
        raise ParserError("Node.js가 필요합니다. Node 18+ 및 npm install을 실행하세요.") from exc
    except subprocess.TimeoutExpired as exc:
        raise ParserError("kordoc 변환 시간이 초과되었습니다.") from exc
    try:
        response = json.loads(completed.stdout)
    except json.JSONDecodeError as exc:
        raise ParserError(f"kordoc 응답을 읽을 수 없습니다: {completed.stderr.strip()}") from exc
    if not response.get("ok"):
        raise ParserError(response.get("error", "kordoc 변환 실패"))
    return response["result"]


def parse_document(path: Path):
    result = invoke("parse", {"buffer": base64.b64encode(path.read_bytes()).decode("ascii")})
    markdown = result["markdown"].strip()
    sections = _markdown_sections(markdown)
    return create_document(path, sections, ["kordoc parse(buffer) → Markdown"])


def markdown_to_hwpx(markdown: str) -> bytes:
    result = invoke("markdownToHwpx", {"markdown": markdown})
    return base64.b64decode(result["buffer"])


def fill_form(source: bytes, values: dict[str, str], output_format: str = "markdown") -> dict[str, Any]:
    return invoke(
        "fillForm",
        {
            "buffer": base64.b64encode(source).decode("ascii"),
            "values": values,
            "outputFormat": output_format,
        },
    )


def compare_documents(left: bytes, right: bytes) -> dict[str, Any]:
    return invoke(
        "compare",
        {"left": base64.b64encode(left).decode("ascii"), "right": base64.b64encode(right).decode("ascii")},
    )


def _markdown_sections(markdown: str) -> list[ParsedSection]:
    parts = [part.strip() for part in markdown.split("\n\n") if part.strip()]
    return [ParsedSection(text=part, location=f"section {index}") for index, part in enumerate(parts, 1)]
