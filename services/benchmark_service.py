import json
import os

from services.parser_service import (
    parse_assessment
)
from tests.test_output_format import (
    validate_output_format
)
from services.framework_validation_service import (
    validate_framework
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


def evaluate_scenario(
    scenario,
    assessment,
    provider,
    model,
    metrics=None
):
    parsed = parse_assessment(assessment)
    obtained_score = parsed.get("risk_score")
    obtained_level = parsed.get("risk_level")
    expected_level = scenario["expected_risk_level"]
    expected_min = scenario["expected_score_min"]
    expected_max = scenario["expected_score_max"]
    output_format_pass = validate_output_format(assessment)
    score_pass = (
        obtained_score is not None
        and expected_min <= obtained_score <= expected_max
    )
    level_pass = obtained_level == expected_level
    if (
        isinstance(obtained_score, int)
        and 1 <= obtained_score <= 10
        and isinstance(obtained_level, str)
    ):
        framework_validation = validate_framework(
            assessment,
            parsed,
            scenario.get("environment"),
            scenario.get("rollback")
        )
    else:
        framework_validation = {
            "overall_pass": False,
            "error": "Risk score or level is missing or invalid."
        }

    result_metrics = metrics or {}
    framework_pass = framework_validation["overall_pass"]

    return {
        "scenario": scenario["scenario_name"],
        "provider": provider,
        "model": model,
        "expected_level": expected_level,
        "obtained_level": obtained_level,
        "expected_score_range": f"{expected_min}-{expected_max}",
        "obtained_score": obtained_score,
        "level_pass": level_pass,
        "score_pass": score_pass,
        "output_format_pass": output_format_pass,
        "framework_pass": framework_pass,
        "framework_validation": framework_validation,
        "benchmark_pass": (
            level_pass
            and score_pass
            and output_format_pass
            and framework_pass
        ),
        **result_metrics
    }