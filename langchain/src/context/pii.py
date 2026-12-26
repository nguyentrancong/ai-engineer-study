# src/context/pii.py
import re

_EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")

# Dấu phân cách giữa các chữ số; không gồm xuống dòng để không ăn sang dòng kế tiếp
_SEP = r"[\x20\t\u00a0.\-()]{0,3}"
_YEAR = r"(?:19|20)\d{2}"

_PHONE = re.compile(
    rf"""
    (?<![\d+])
    (?!0\d{_SEP}{_YEAR}{_SEP}{_YEAR}(?!\d))      # "03.2019 - 2023" là thời gian, không phải SĐT
    (?:
        (?:\(?(?:\+|00)?84\)?{_SEP}(?:0{_SEP})?  # +84, 0084, (+84), +84 (0)
          |\(?0{_SEP})
        (?:[35789](?:{_SEP}\d){{8}}              # di động: 10 số tính cả số 0
          |[12](?:{_SEP}\d){{9}})                # cố định 02x và đầu số cũ 01x: 11 số
      |\(?\+\d(?:{_SEP}\d){{7,14}}               # số quốc tế khác
    )
    (?!\d)
    """,
    re.VERBOSE,
)


def redact_pii(raw_cv: str) -> str:
    """Ẩn thông tin nhạy cảm (Email, SĐT) trước khi gửi ra ngoài."""
    text = _EMAIL.sub("[REDACTED_EMAIL]", raw_cv)
    text = _PHONE.sub("[REDACTED_PHONE]", text)
    return text.strip()
