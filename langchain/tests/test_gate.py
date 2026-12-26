import unittest

from src.guardrails.gate import decide_gate
from src.schemas import CVAssessment, VerificationReport


def decide(skills=("Python", "FastAPI"), gaps=(), review=False, grounded=True, unsupported=()):
    assessment = CVAssessment(
        years_experience=3, matched_skills=list(skills), gaps=list(gaps),
        evidence=[], needs_human_review=review,
    )
    report = VerificationReport(
        is_grounded=grounded, missing_quotes=[], unsupported_skills=list(unsupported),
        unsupported_claims=[], years_supported=True,
    )
    return decide_gate(assessment, report)


class DecideGateTest(unittest.TestCase):
    def test_advances_when_everything_checks_out(self):
        self.assertEqual(decide(), "auto_advance")

    def test_sends_doubtful_profiles_to_hr(self):
        for case in [
            {"grounded": False}, {"review": True}, {"gaps": ["Docker"]},
            {"skills": ["Python"]}, {"skills": ["Python", "python "]}, {"unsupported": ["FastAPI"]},
        ]:
            with self.subTest(case=case):
                self.assertEqual(decide(**case), "human_review")


if __name__ == "__main__":
    unittest.main()
