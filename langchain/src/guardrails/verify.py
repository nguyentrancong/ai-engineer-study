# src/guardrails/verify.py
import re
import unicodedata

from src.schemas import CVAssessment, VerificationReport

MIN_QUOTE_LENGTH = 3


def _normalize(text: str) -> str:
    # NFC: chữ có dấu trích từ PDF thường ở dạng tổ hợp (NFD)
    text = unicodedata.normalize("NFC", text)
    return re.sub(r"\s+", " ", text).strip().lower()


def _contains_phrase(normalized_cv: str, phrase: str) -> bool:
    """Tìm trọn từ, để "C" không khớp với "C++" hay một chữ cái trong từ khác."""
    normalized = _normalize(phrase)
    if not normalized:
        return False
    return re.search(rf"(?<!\w){re.escape(normalized)}(?![\w+#])", normalized_cv) is not None


def verify_assessment(cv_redacted: str, assessment: CVAssessment) -> VerificationReport:
    """Kiểm tra evidence_quote và matched_skills có thực sự nằm trong CV đã lọc không."""
    normalized_cv = _normalize(cv_redacted)
    missing = [
        item.evidence_quote
        for item in assessment.evidence
        if len(_normalize(item.evidence_quote)) < MIN_QUOTE_LENGTH
        or not _contains_phrase(normalized_cv, item.evidence_quote)
    ]
    unsupported = [
        skill for skill in assessment.matched_skills
        if not _contains_phrase(normalized_cv, skill)
    ]
    return VerificationReport(
        # Không có bằng chứng nào thì không được coi là đã kiểm chứng
        is_grounded=bool(assessment.evidence) and not missing,
        missing_quotes=missing,
        unsupported_skills=unsupported,
    )
