import re


def parse_assessment(assessment):

    result = {}

    score = re.search(
        r"Risk Score:\s*(\d+)",
        assessment
    )

    level = re.search(
        r"Risk Level:\s*(\w+)",
        assessment
    )

    impact = re.search(
        r"Business Impact:\s*(\w+)",
        assessment
    )

    opinion = re.search(
        r"CAB Opinion:\s*(.+)",
        assessment,
        re.DOTALL
    )

    result["risk_score"] = (
        int(score.group(1))
        if score else None
    )

    result["risk_level"] = (
        level.group(1)
        if level else None
    )

    result["business_impact"] = (
        impact.group(1)
        if impact else None
    )

    result["cab_opinion"] = (
        opinion.group(1).strip()
        if opinion else None
    )

    return result