# src/context/loader.py
from pathlib import Path


def load_text_file(file_path: str) -> str:
    """
    Đọc nội dung CV từ file text.
    (Mở rộng sau: thêm pypdf hoặc python-docx tại đây để đọc PDF/DOCX).
    """
    return Path(file_path).read_text(encoding="utf-8")