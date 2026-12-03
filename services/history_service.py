import json
import os

from datetime import datetime


ASSESSMENTS_DIR = "data/assessments"


def save_assessment(record):

    os.makedirs(
        ASSESSMENTS_DIR,
        exist_ok=True
    )

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    filename = f"{timestamp}.json"

    filepath = os.path.join(
        ASSESSMENTS_DIR,
        filename
    )

    with open(
        filepath,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            record,
            file,
            indent=4,
            ensure_ascii=False
        )

    return filepath