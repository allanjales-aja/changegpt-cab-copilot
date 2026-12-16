import re
import unittest


EXPECTED_FIELDS = [
    "Risk Level",
    "Risk Score",
    "Business Impact",
    "Risk Justification",
    "Recommendations",
    "CAB Opinion"
]


def validate_output_format(
    assessment
):

    for field in EXPECTED_FIELDS:

        if field not in assessment:

            return False

    opinion = re.search(
        r"CAB Opinion:\s*(.+)",
        assessment,
        re.DOTALL
    )
    if not opinion:
        return False

    cab_opinion = opinion.group(1).strip()
    if not cab_opinion:
        return False

    invalid_opinions = (
        r"\bnot available\b",
        r"\bnot applicable\b",
        r"\bas this is an assessment\b",
        r"\bunable to (?:provide|give) (?:a )?(?:cab )?opinion\b"
    )
    return not any(
        re.search(pattern, cab_opinion, re.IGNORECASE)
        for pattern in invalid_opinions
    )


class OutputFormatTests(unittest.TestCase):
    def test_rejects_placeholder_cab_opinion(self):
        assessment = """
Risk Level:
Critical

Risk Score:
10

Business Impact:
High

Risk Justification:
High operational risk.

Recommendations:
Escalate to CAB.

CAB Opinion:
Not Available (as this is an assessment)
"""
        self.assertFalse(validate_output_format(assessment))

    def test_accepts_actionable_cab_opinion(self):
        assessment = """
Risk Level:
Critical

Risk Score:
10

Business Impact:
High

Risk Justification:
High operational risk.

Recommendations:
Provide rollback and testing evidence.

CAB Opinion:
Reject the change until a tested rollback plan and CAB review are completed.
"""
        self.assertTrue(validate_output_format(assessment))


if __name__ == "__main__":
    unittest.main()