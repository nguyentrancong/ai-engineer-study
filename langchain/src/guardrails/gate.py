# src/guardrails/gate.py
from src.schemas import CVAssessment, VerificationReport


def decide_gate(assessment: CVAssessment, report: VerificationReport) -> str:
    """Luật nghiệp vụ quyết định luồng đi tiếp của hồ sơ."""
    if not report.is_grounded or report.unsupported_skills or assessment.needs_human_review:
        return "human_review"

    distinct_skills = {skill.strip().lower() for skill in assessment.matched_skills}
    if len(distinct_skills) >= 2 and len(assessment.gaps) == 0:
        return "auto_advance"

    return "human_review"
