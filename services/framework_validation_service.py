from tests.test_required_sections import (
    validate_required_sections
)

from tests.test_risk_classification import (
    validate_risk_classification
)

from tests.test_output_format import (
    validate_output_format
)

from tests.test_policy_alignment import (
    validate_policy_alignment
)

from tests.test_scoring_model import (
    validate_scoring_model
)


def validate_framework(
    assessment,
    parsed_assessment,
    environment,
    rollback
):

    report = {}

    # Required Sections

    report["required_sections"] = (
        validate_required_sections(
            assessment
        )
    )

    # Output Format

    report["output_format"] = (
        validate_output_format(
            assessment
        )
    )

    # Risk Classification

    report["risk_classification"] = (
        validate_risk_classification(
            parsed_assessment["risk_score"],
            parsed_assessment["risk_level"]
        )
    )

    # Policy Alignment

    report["policy_alignment"] = (
        validate_policy_alignment(
            environment,
            rollback,
            parsed_assessment[
                "risk_level"
            ]
        )
    )

    # Scoring Model

    score = parsed_assessment[
        "risk_score"
    ]

    if score <= 3:

        expected_min = 1
        expected_max = 3

    elif score <= 6:

        expected_min = 4
        expected_max = 6

    elif score <= 8:

        expected_min = 7
        expected_max = 8

    else:

        expected_min = 9
        expected_max = 10

    report["scoring_model"] = (
        validate_scoring_model(
            score,
            expected_min,
            expected_max
        )
    )

    report["overall_pass"] = all(
        [
            report[
                "required_sections"
            ]["passed"],

            report[
                "output_format"
            ],

            report[
                "risk_classification"
            ]["passed"],

            report[
                "policy_alignment"
            ],

            report[
                "scoring_model"
            ]
        ]
    )
    
    report["assessment_data"] = {
    "risk_score":
        parsed_assessment["risk_score"],

    "risk_level":
        parsed_assessment["risk_level"]
    }

    return report