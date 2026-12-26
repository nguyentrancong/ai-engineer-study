# src/context/docx_loader.py
from pathlib import Path

from docx import Document
from docx.table import Table


def _read_blocks(container) -> list[str]:
    """Đọc đoạn văn và bảng theo đúng thứ tự xuất hiện, kể cả bảng lồng trong ô."""
    chunks: list[str] = []
    for block in container.iter_inner_content():
        if isinstance(block, Table):
            chunks.extend(_read_table(block))
        elif block.text.strip():
            chunks.append(block.text.strip())
    return chunks


def _read_table(table: Table) -> list[str]:
    rows: list[str] = []
    seen = set()  # ô gộp được python-docx trả về nhiều lần
    for row in table.rows:
        cells: list[str] = []
        for cell in row.cells:
            if cell._tc in seen:
                continue
            seen.add(cell._tc)
            text = "\n".join(_read_blocks(cell))
            if text:
                cells.append(text)
        if cells:
            rows.append(" | ".join(cells))
    return rows


def _read_margins(doc, kind: str) -> list[str]:
    """Đọc header hoặc footer; nội dung giống nhau giữa các section chỉ lấy một lần."""
    chunks: list[str] = []
    for section in doc.sections:
        parts = [getattr(section, kind)]
        if section.different_first_page_header_footer:
            parts.insert(0, getattr(section, f"first_page_{kind}"))
        for part in parts:
            if not part.is_linked_to_previous:
                chunks.extend(_read_blocks(part))
    return list(dict.fromkeys(chunks))


def read_docx(path: Path) -> str:
    """Đọc header, thân (đoạn văn và bảng) rồi footer của file DOCX."""
    doc = Document(str(path))
    chunks = _read_margins(doc, "header") + _read_blocks(doc) + _read_margins(doc, "footer")
    return "\n".join(chunks).strip()
