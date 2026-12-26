import unicodedata
import unittest

from src.guardrails.verify import verify_assessment
from src.schemas import CVAssessment, EvidenceItem

CV = "Kinh nghiệm: 3 năm làm Backend Developer.\nKỹ năng: Python, C++, FastAPI."


def assess(quotes, skills=("Python",), claim="x", years=3):
    return CVAssessment(
        years_experience=years,
        matched_skills=list(skills),
        gaps=[],
        evidence=[EvidenceItem(claim=claim, evidence_quote=q) for q in quotes],
        needs_human_review=False,
    )


class VerifyAssessmentTest(unittest.TestCase):
    def test_accepts_real_quote(self):
        self.assertTrue(verify_assessment(CV, assess(["3 năm làm  Backend Developer"])).is_grounded)

    def test_rejects_missing_blank_or_trivial_evidence(self):
        for quotes in [[], [""], ["  "], ["p"], ["10 năm COBOL"], ["làm"], ["3 năm làm Backend", "10 năm COBOL"]]:
            with self.subTest(quotes=quotes):
                self.assertFalse(verify_assessment(CV, assess(quotes)).is_grounded)

    def test_rejects_claim_not_backed_by_quote(self):
        report = verify_assessment(CV, assess(["3 năm làm Backend"], claim="30 năm kinh nghiệm"))
        self.assertEqual(report.unsupported_claims, ["30 năm kinh nghiệm"])
        self.assertFalse(report.is_grounded)

    def test_rejects_years_not_backed_by_quotes(self):
        for quotes, years in [(["3 năm làm Backend"], 30), (["làm Backend Developer"], 3)]:
            with self.subTest(quotes=quotes):
                report = verify_assessment(CV, assess(quotes, years=years))
                self.assertFalse(report.years_supported)
                self.assertFalse(report.is_grounded)

    def test_derives_years_from_work_period(self):
        cv = "Công ty X (03/2019 - 05/2023) Backend"
        quote = ["Công ty X (03/2019 - 05/2023)"]
        self.assertTrue(verify_assessment(cv, assess(quotes=quote, claim="Có 4 năm làm Backend", years=4)).is_grounded)
        self.assertFalse(verify_assessment(cv, assess(quotes=quote, claim="Có 9 năm làm Backend", years=9)).is_grounded)

    def test_matches_across_unicode_forms(self):
        nfd_cv = unicodedata.normalize("NFD", CV)
        self.assertTrue(verify_assessment(nfd_cv, assess(["Kinh nghiệm: 3 năm"])).is_grounded)

    def test_reports_skills_absent_from_cv(self):
        report = verify_assessment(CV, assess(["Python"], ["python", "C++", "C", "COBOL", ""]))
        self.assertEqual(report.unsupported_skills, ["C", "COBOL", ""])


if __name__ == "__main__":
    unittest.main()
