import json
import os

from datetime import datetime


BENCHMARK_RESULTS_DIR = "evaluation/benchmark_results"


def save_benchmark_results(results):

    os.makedirs(
        BENCHMARK_RESULTS_DIR,
        exist_ok=True
    )

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    filename = f"benchmark_{timestamp}.json"

    filepath = os.path.join(
        BENCHMARK_RESULTS_DIR,
        filename
    )

    payload = {
        "timestamp":
            datetime.now().isoformat(),

        "results":
            results
    }

    with open(
        filepath,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            payload,
            file,
            indent=4,
            ensure_ascii=False
        )

    return filepath