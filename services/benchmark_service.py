import json
import os

from services.risk_service import (
    analyze_change
)

from services.parser_service import (
    parse_assessment
)
from config.settings import (
    CURRENT_PROVIDER,
    MODEL_NAME
)


SCENARIOS_DIR = "evaluation/scenarios"


def load_scenarios():

    scenarios = []

    if not os.path.exists(
        SCENARIOS_DIR
    ):
        return scenarios

    for filename in os.listdir(
        SCENARIOS_DIR
    ):

        if filename.endswith(".json"):

            filepath = os.path.join(
                SCENARIOS_DIR,
                filename
            )

            with open(
                filepath,
                "r",
                encoding="utf-8"
            ) as file:

                scenario = json.load(
                    file
                )

                scenarios.append(
                    scenario
                )

    return scenarios


def execute_benchmark():

    benchmark_results = []

    scenarios = load_scenarios()

    for scenario in scenarios:

        assessment = analyze_change(
            scenario["title"],
            scenario["description"],
            scenario["system"],
            scenario["environment"],
            scenario["downtime"],
            scenario["rollback"]
        )

        parsed = parse_assessment(
            assessment
        )

        obtained_score = parsed.get(
            "risk_score"
        )

        obtained_level = parsed.get(
            "risk_level"
        )

        expected_level = scenario[
            "expected_risk_level"
        ]

        expected_min = scenario[
            "expected_score_min"
        ]

        expected_max = scenario[
            "expected_score_max"
        ]

        score_pass = False

        if obtained_score is not None:

            score_pass = (
                expected_min
                <= obtained_score
                <= expected_max
            )

        level_pass = (
            obtained_level
            == expected_level
        )
        
        benchmark_pass = (
            level_pass
            and score_pass
        )
        
        benchmark_results.append(
        {
        "scenario":
            scenario["scenario_name"],

        "provider":
            CURRENT_PROVIDER,

        "model":
            MODEL_NAME,

        "expected_level":
            expected_level,

        "obtained_level":
            obtained_level,

        "expected_score_range":
            f"{expected_min}-{expected_max}",

        "obtained_score":
            obtained_score,

        "level_pass":
            level_pass,

        "score_pass":
            score_pass,

        "benchmark_pass":
            benchmark_pass
        }
        )


    return benchmark_results