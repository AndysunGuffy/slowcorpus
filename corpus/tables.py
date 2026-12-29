from __future__ import annotations

import html
import re
from dataclasses import dataclass
from typing import Any

from bs4 import Tag


_SEP_CELL_RE = re.compile(r"^:?-{2,}:?$")
_PIPE_SPLIT_RE = re.compile(r"(?<!\\)\|")
_INLINE_CODE_RE = re.compile(r"`([^`\n]+)`")
_INLINE_BOLD_RE = re.compile(r"\*\*([^*\n]+)\*\*")


@dataclass
class ParsedTable:
    headers: list[str]
    alignments: list[str]
    rows: list[list[str]]


def _split_pipe_row(line: str) -> list[str]:
    """Split a GFM pipe-table line into cells, preserving leading empty cells like `|  | vLLM | SGLang |`."""
    s = (line or "").strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    return [cell.replace("\\|", "|").strip() for cell in _PIPE_SPLIT_RE.split(s)]


def _normalize_row(cells: list[str], col_count: int) -> list[str]:
    if len(cells) == col_count:
        return cells
    if len(cells) < col_count:
        return cells + [""] * (col_count - len(cells))
    return cells[: col_count - 1] + [" | ".join(cells[col_count - 1 :])]


def parse_markdown_table(text: str) -> ParsedTable | None:
    """Parse a strict GFM pipe table. Returns None for normal code or ASCII timelines."""
    raw = (text or "").strip()
    if not raw or "|" not in raw:
        return None
    lines = [ln.strip() for ln in raw.splitlines() if ln.strip()]
    if len(lines) < 2:
        return None
    if "|" not in lines[0] or "|" not in lines[1]:
        return None

    sep_cells = _split_pipe_row(lines[1])
    if len(sep_cells) < 2 or not all(_SEP_CELL_RE.match(c) for c in sep_cells):
        return None

    col_count = len(sep_cells)
    header_cells = _split_pipe_row(lines[0])
    if abs(len(header_cells) - col_count) > 1 or len(header_cells) < 2:
        return None

    body_lines = lines[2:]
    if any("|" not in ln for ln in body_lines):
        return None

    alignments: list[str] = []
    for c in sep_cells:
        if c.startswith(":") and c.endswith(":"):
            alignments.append("center")
        elif c.endswith(":"):
            alignments.append("right")
        else:
            alignments.append("left")

    headers = _normalize_row(header_cells, col_count)
    rows = [_normalize_row(_split_pipe_row(ln), col_count) for ln in body_lines]
    return ParsedTable(headers=headers, alignments=alignments, rows=rows)


def is_markdown_table(text: str) -> bool:
    return parse_markdown_table(text) is not None


def format_inline_cell_html(cell: str) -> str:
    """Escape HTML and format inline `code` and **bold** inside table cells."""
    escaped = html.escape(cell or "")
    escaped = _INLINE_CODE_RE.sub(r"<code>\1</code>", escaped)
    escaped = _INLINE_BOLD_RE.sub(r"<strong>\1</strong>", escaped)
    return escaped


def build_bilingual_table_view(orig_text: str, zh_text: str = "") -> dict[str, Any] | None:
    """Build a template-ready bilingual table payload supporting all 4 reading modes."""
    t_en = parse_markdown_table(orig_text)
    if t_en is None:
        return None

    t_zh = parse_markdown_table(zh_text) if (zh_text or "").strip() else None

    if t_zh is not None and len(t_zh.headers) == len(t_en.headers) and len(t_zh.rows) == len(t_en.rows):
        headers = []
        for idx, en_c in enumerate(t_en.headers):
            zh_c = t_zh.headers[idx]
            has_zh = bool(zh_c and zh_c != en_c)
            headers.append(
                {
                    "en_html": format_inline_cell_html(en_c),
                    "zh_html": format_inline_cell_html(zh_c),
                    "has_zh": has_zh,
                    "align": t_en.alignments[idx],
                }
            )
        rows = []
        for r_idx, en_row in enumerate(t_en.rows):
            zh_row = t_zh.rows[r_idx]
            row_cells = []
            for c_idx, en_c in enumerate(en_row):
                zh_c = zh_row[c_idx]
                has_zh = bool(zh_c and zh_c != en_c)
                row_cells.append(
                    {
                        "en_html": format_inline_cell_html(en_c),
                        "zh_html": format_inline_cell_html(zh_c),
                        "has_zh": has_zh,
                        "align": t_en.alignments[c_idx],
                    }
                )
            rows.append(row_cells)
        return {
            "paired": True,
            "alignments": t_en.alignments,
            "headers": headers,
            "rows": rows,
        }

    def _pack_single(tbl: ParsedTable) -> dict[str, Any]:
        return {
            "alignments": tbl.alignments,
            "headers": [format_inline_cell_html(c) for c in tbl.headers],
            "rows": [[format_inline_cell_html(c) for c in r] for r in tbl.rows],
        }

    return {
        "paired": False,
        "en": _pack_single(t_en),
        "zh": _pack_single(t_zh) if t_zh is not None else None,
        "has_zh": t_zh is not None,
    }


def html_table_to_markdown(table_tag: Tag) -> str | None:
    """Convert a semantic HTML <table> element into normalized GFM Markdown pipe-table text."""
    rows_raw: list[list[str]] = []
    for tr in table_tag.find_all("tr"):
        if tr.find_parent("table") is not table_tag:
            continue
        cells = tr.find_all(["th", "td"], recursive=False)
        if not cells:
            continue
        row = [
            re.sub(r"\s+", " ", c.get_text(" ", strip=True)).replace("|", "\\|").strip()
            for c in cells
        ]
        if any(row):
            rows_raw.append(row)

    if len(rows_raw) < 2:
        return None
    col_count = max(len(r) for r in rows_raw)
    if col_count < 2:
        return None

    norm_rows = [_normalize_row(r, col_count) for r in rows_raw]
    header = norm_rows[0]
    body = norm_rows[1:]
    lines = [
        "| " + " | ".join(header) + " |",
        "|" + "|".join("---" for _ in range(col_count)) + "|",
    ]
    for r in body:
        lines.append("| " + " | ".join(r) + " |")
    return "\n".join(lines)
