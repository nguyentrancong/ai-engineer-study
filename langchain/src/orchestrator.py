# src/orchestrator.py
from src.config import load_settings
from src.context.pii import redact_pii
from src.core.chain import build_cv_chain
from src.core.prompts import PROMPT_VERSION, strip_cv_tags
from src.guardrails.gate import decide_gate
from src.guardrails.verify import verify_assessment
from src.observability.audit import log_audit_event


def run_harness(jd: str, raw_cv: str) -> dict:
    """Điều phối luồng: Context -> Core (AI) -> Guardrails -> Observability."""
    settings = load_settings()
    result = {
        "audit": {
            "model": settings.openai_model,
            "prompt_version": PROMPT_VERSION,
        },
        "decision": "human_review",
        "verification": None,
        "assessment": None,
        "error": None,
    }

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
        result["decision"] = decide_gate(assessment, report)
        result["verification"] = report.model_dump()
        result["assessment"] = assessment.model_dump()

    # 4. Observability (Lưu log)
    log_audit_event(settings.audit_log_path, result)
    return result
