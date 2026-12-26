# src/observability/audit.py
import json
from datetime import datetime, timezone
from pathlib import Path


def log_audit_event(log_path: str, record: dict) -> None:
    """Ghi 1 dòng JSON vào file audit.jsonl kèm thời gian UTC."""
    path = Path(log_path)
    path.parent.mkdir(parents=True, exist_ok=True)  # Tự tạo thư mục logs/ nếu chưa có

    entry = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        **record,
    }
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")