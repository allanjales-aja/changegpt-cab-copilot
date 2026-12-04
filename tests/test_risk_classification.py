def validate_risk_classification(
    score,
    level
):

    if 1 <= score <= 3:
        expected = "Low"

    elif 4 <= score <= 6:
        expected = "Medium"

    elif 7 <= score <= 8:
        expected = "High"

    elif 9 <= score <= 10:
        expected = "Critical"

    else:
        return {
            "passed": False,
            "error": "Invalid score"
        }

    return {
        "passed": expected == level,
        "expected": expected,
        "obtained": level
    }
