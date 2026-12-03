import json
import os

ASSESSMENTS_DIR = "data/assessments"


def load_assessments():

    assessments = []

    if not os.path.exists(
        ASSESSMENTS_DIR
    ):
        return assessments

    for filename in os.listdir(
        ASSESSMENTS_DIR
    ):

        if not filename.endswith(
            ".json"
        ):
            continue

        filepath = os.path.join(
            ASSESSMENTS_DIR,
            filename
        )

        with open(
            filepath,
            "r",
            encoding="utf-8"
        ) as file:

            data = json.load(file)

            assessments.append(data)

    return assessments

def calculate_metrics():

    assessments = load_assessments()

    valid_assessments = [
        item
        for item in assessments
        if item.get("risk_score") is not None
    ]

    total = len(valid_assessments)

    if total == 0:

        return {
            "total": 0,
            "average_score": 0,
            "critical": 0,
            "production": 0
        }

    average_score = sum(
        item.get("risk_score", 0)
        for item in valid_assessments
    ) / total

    critical = sum(
        1
        for item in valid_assessments
        if item.get("risk_level") == "Critical"
    )

    production = sum(
        1
        for item in valid_assessments
        if item.get("environment") == "Production"
    )

    return {
        "total": total,
        "average_score": round(
            average_score,
            2
        ),
        "critical": critical,
        "production": production
    }