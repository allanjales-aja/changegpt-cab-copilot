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

    return True