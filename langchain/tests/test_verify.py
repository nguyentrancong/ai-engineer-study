import unicodedata
import unittest

from src.guardrails.verify import verify_assessment
from src.schemas import CVAssessment, EvidenceItem

CV = "Kinh nghiệm: 3 năm làm Backend Developer.\nKỹ năng: Python, C++, FastAPI."


def assess(quotes, skills=("Python",)):
    return CVAssessment(
        years_experience=3,
        matched_skills=list(skills),
        gaps=[],
        evidence=[EvidenceItem(claim="x", evidence_quote=q) for q in quotes],
        needs_human_review=False,
    )


class VerifyAssessmentTest(unittest.TestCase):
    def test_accepts_real_quote(self):
        self.assertTrue(verify_assessment(CV, assess(["3 năm làm  Backend Developer"])).is_grounded)

    def test_rejects_missing_blank_or_trivial_evidence(self):
        for quotes in [[], [""], ["  "], ["p"], ["10 năm COBOL"], ["Python", "10 năm COBOL"]]:
            with self.subTest(quotes=quotes):
                self.assertFalse(verify_assessment(CV, assess(quotes)).is_grounded)

    def test_matches_across_unicode_forms(self):
        nfd_cv = unicodedata.normalize("NFD", CV)
        self.assertTrue(verify_assessment(nfd_cv, assess(["Kinh nghiệm: 3 năm"])).is_grounded)

    def test_reports_skills_absent_from_cv(self):
        report = verify_assessment(CV, assess(["Python"], ["python", "C++", "C", "COBOL", ""]))
        self.assertEqual(report.unsupported_skills, ["C", "COBOL", ""])


if __name__ == "__main__":
    unittest.main()
