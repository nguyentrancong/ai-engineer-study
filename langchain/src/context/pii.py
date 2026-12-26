# src/context/pii.py
import re

_EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")

# Dấu phân cách giữa các chữ số; không gồm xuống dòng để không ăn sang dòng kế tiếp.
# \u2010-\u2015 là các loại gạch ngang, Word hay tự đổi "-" thành "–".
_SEP_CHAR = r"[\x20\t\u00a0.\-\u2010-\u2015/()]"
_SEP = rf"{_SEP_CHAR}{{0,3}}"
_GAP = rf"{_SEP_CHAR}{{1,3}}"
_YEAR = r"(?:19|20)\d{2}"

_PHONE = re.compile(
    rf"""
    (?<![\d+])
    # Mốc thời gian không phải SĐT: "03.2019 - 2023", "(02/2019 - 5/2023)", "05/12/1999"
    (?!\(?0\d{_GAP}{_YEAR}{_GAP}(?:\d{{1,2}}{_GAP})?{_YEAR}(?!\d))
    (?!\(?0\d{_GAP}\d{{1,2}}{_GAP}{_YEAR}(?!\d))
    (?:
        (?:\(?(?:\+|00)84\)?{_SEP}(?:0{_SEP})?   # +84, 0084, (+84), +84 (0)
          |\(84\){_SEP}
          |\(?0{_SEP})
        (?:[35789](?:{_SEP}\d){{8}}              # di động: 10 số tính cả số 0
          |[12](?:{_SEP}\d){{9}})                # cố định 02x và đầu số cũ 01x: 11 số
      |84[35789]\d{{8}}                          # 84 không có dấu +: chỉ nhận khi viết liền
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
