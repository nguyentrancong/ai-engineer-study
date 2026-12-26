# src/context/pdf_loader.py
from pathlib import Path

from pypdf import PageObject, PdfReader


def _has_content(page: PageObject) -> bool:
    contents = page.get_contents()
    return contents is not None and bool(contents.get_data().strip())


def read_pdf(path: Path) -> tuple[str, int]:
    """Trả về text của file PDF và số trang có nội dung nhưng không bóc được chữ (ảnh scan)."""
    pages_text: list[str] = []
    unreadable_pages = 0
    for page in PdfReader(path).pages:
        text = (page.extract_text() or "").strip()
        if text:
            pages_text.append(text)
        elif _has_content(page):
            unreadable_pages += 1
    return "\n".join(pages_text), unreadable_pages
