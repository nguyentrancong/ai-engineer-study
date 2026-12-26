# src/guardrails/verify.py
import re
import unicodedata
from datetime import date

from src.schemas import CVAssessment, EvidenceItem, VerificationReport

MIN_QUOTE_WORDS = 2

_NUMBER = re.compile(r"\d+(?:[.,]\d+)?")
_DURATION = re.compile(r"(\d+(?:[.,]\d+)?)\s*\+?\s*(?:năm|years?|yrs?)(?!\w)")
_CALENDAR_YEAR = re.compile(r"(?<!\d)(?:19|20)\d{2}(?!\d)")
_PRESENT = re.compile(r"(?<!\w)(?:nay|hiện tại|present|now|current)(?!\w)")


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


def _to_float(number: str) -> float:
    return float(number.replace(",", "."))


def _supported_years(quotes: list[str]) -> float:
    """Số năm kinh nghiệm tối đa mà các câu trích chứng minh được."""
    text = _normalize(" \n ".join(quotes))
    # Bỏ qua "2019 năm...": đó là năm dương lịch, không phải thời lượng
    durations = [years for years in map(_to_float, _DURATION.findall(text)) if years < 100]

    calendar_years = [int(year) for year in _CALENDAR_YEAR.findall(text)]
    if calendar_years and _PRESENT.search(text):
        calendar_years.append(date.today().year)
    if len(calendar_years) >= 2:
        # +1 vì "2019 - 2023" có thể kéo dài từ đầu 2019 tới cuối 2023
        durations.append(max(calendar_years) - min(calendar_years) + 1)
    return max(durations, default=0)


def _claim_matches_quote(item: EvidenceItem) -> bool:
    """Mọi con số trong claim phải có trong câu trích, hoặc là số năm suy ra được từ nó."""
    claim = _normalize(item.claim)
    quote_numbers = set(map(_to_float, _NUMBER.findall(_normalize(item.evidence_quote))))
    unmatched = set(map(_to_float, _NUMBER.findall(claim))) - quote_numbers
    durations = set(map(_to_float, _DURATION.findall(claim)))
    return unmatched <= durations and max(unmatched, default=0) <= _supported_years([item.evidence_quote])


def verify_assessment(cv_redacted: str, assessment: CVAssessment) -> VerificationReport:
    """Đối chiếu evidence, claim, số năm và kỹ năng với CV đã lọc."""
    normalized_cv = _normalize(cv_redacted)
    missing: list[str] = []
    unsupported_claims: list[str] = []
    valid_quotes: list[str] = []
    for item in assessment.evidence:
        quote = item.evidence_quote
        if len(quote.split()) < MIN_QUOTE_WORDS or not _contains_phrase(normalized_cv, quote):
            missing.append(quote)
            continue
        valid_quotes.append(quote)
        if not _claim_matches_quote(item):
            unsupported_claims.append(item.claim)

    unsupported_skills = [
        skill for skill in assessment.matched_skills
        if not _contains_phrase(normalized_cv, skill)
    ]
    years_supported = assessment.years_experience <= _supported_years(valid_quotes)
    return VerificationReport(
        # Không có bằng chứng nào thì không được coi là đã kiểm chứng
        is_grounded=bool(valid_quotes) and not missing and not unsupported_claims and years_supported,
        missing_quotes=missing,
        unsupported_skills=unsupported_skills,
        unsupported_claims=unsupported_claims,
        years_supported=years_supported,
    )
