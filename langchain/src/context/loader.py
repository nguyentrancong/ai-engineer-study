# src/context/loader.py
from dataclasses import dataclass
from pathlib import Path

from src.context.docx_loader import read_docx
from src.context.pdf_loader import read_pdf


@dataclass(frozen=True)
class LoadedCV:
    text: str
    unreadable_pages: int = 0  # số trang PDF dạng ảnh scan, nội dung không có trong text


def load_cv(file_path: str) -> LoadedCV:
    """
    Hàm chính của Tầng Context: tự nhận diện định dạng file và trả về văn bản thô.
    Chặn sớm các lỗi file không tồn tại, sai định dạng, hoặc PDF dạng ảnh scan (không có text).
    """
    path = Path(file_path)
    if not path.is_file():
        raise FileNotFoundError(f"Không tìm thấy file CV tại: {file_path}")

    unreadable_pages = 0
    ext = path.suffix.lower()
    if ext == ".pdf":
        text, unreadable_pages = read_pdf(path)
    elif ext == ".docx":
        text = read_docx(path)
    elif ext == ".txt":
        text = path.read_text(encoding="utf-8-sig").strip()
    else:
        raise ValueError(f"Định dạng chưa hỗ trợ: {ext}. Chỉ nhận .pdf, .docx, .txt")

    # Chặn sớm trường hợp PDF là ảnh chụp/scan (pypdf không bóc được chữ)
    if not text:
        raise ValueError(
            f"Không trích xuất được chữ từ '{path.name}'. "
            "Có thể đây là file PDF dạng ảnh scan (cần OCR)."
        )

    return LoadedCV(text=text, unreadable_pages=unreadable_pages)
