REQUIRED_SECTIONS = [
    "Risk Level",
    "Risk Score",
    "Business Impact",
    "Risk Justification",
    "Recommendations",
    "CAB Opinion"
]


def validate_required_sections(
    assessment
):

    missing = []

    for section in REQUIRED_SECTIONS:

        if section not in assessment:

            missing.append(section)

    return {
        "passed": len(missing) == 0,
        "missing_sections": missing
    }