# src/orchestrator.py
import hashlib
import logging
from pathlib import Path

from src.config import Settings, load_settings
from src.context.loader import load_cv
from src.context.pii import redact_pii
from src.core.chain import build_cv_chain
from src.core.prompts import PROMPT_VERSION, strip_cv_tags
from src.guardrails.gate import decide_gate
from src.guardrails.verify import verify_assessment
from src.observability.audit import log_audit_event

logger = logging.getLogger(__name__)


def _cv_id(content: bytes) -> str:
    """Mã hồ sơ tính từ nội dung; không ghi tên file vì thường chứa tên, SĐT ứng viên."""
    return hashlib.sha256(content).hexdigest()[:16]


def _new_result(settings: Settings, cv_id: str | None) -> dict:
    """Kết quả mặc định: chưa kiểm chứng được gì thì chuyển HR."""
    return {
        "audit": {
            "cv_id": cv_id,
            "model": settings.openai_model,
            "prompt_version": PROMPT_VERSION,
        },
        "decision": "human_review",
        "unreadable_pages": 0,
        "verification": None,
        "assessment": None,
        "error": None,
    }


def run_harness(jd: str, raw_cv: str, cv_id: str | None = None, unreadable_pages: int = 0) -> dict:
    """Điều phối luồng: Context -> Core (AI) -> Guardrails -> Observability."""
    settings = load_settings()
    result = _new_result(settings, cv_id or _cv_id(raw_cv.encode("utf-8", "replace")))
    result["unreadable_pages"] = unreadable_pages

    # 1. Context Harness
    cv_redacted = strip_cv_tags(redact_pii(raw_cv))

    # 2. Model Core (LangChain)
    chain = build_cv_chain(settings)
    try:
        assessment = chain.invoke({"jd": jd, "cv_redacted": cv_redacted})
    except Exception as exc:
        # Model từ chối, sai schema, lỗi mạng...: chuyển HR và vẫn để lại dấu vết.
        # Chỉ ghi loại lỗi vì message có thể chứa nội dung CV.
        result["error"] = type(exc).__name__
    else:
        # 3. Guardrails (Verify + Gate)
        report = verify_assessment(cv_redacted, assessment)
        # CV đọc thiếu trang thì không được tự động duyệt
        if not unreadable_pages:
            result["decision"] = decide_gate(assessment, report)
        result["verification"] = report.model_dump()
        result["assessment"] = assessment.model_dump()

    # 4. Observability (Lưu log)
    log_audit_event(settings.audit_log_path, result)
    return result


def run_harness_from_file(jd: str, cv_path: str) -> dict:
    """Đọc CV từ file (.pdf, .docx, .txt) rồi đưa vào Harness xử lý."""
    settings = load_settings()
    cv_id = None
    try:
        cv_id = _cv_id(Path(cv_path).read_bytes())
        cv = load_cv(cv_path)
    except Exception as exc:
        # Chi tiết chỉ in ra màn hình; audit log không chứa tên file
        logger.warning("Không đọc được CV: %s", exc)
        result = _new_result(settings, cv_id)
        result["error"] = type(exc).__name__
        log_audit_event(settings.audit_log_path, result)
        return result
    return run_harness(jd, cv.text, cv_id=cv_id, unreadable_pages=cv.unreadable_pages)
