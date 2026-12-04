def validate_policy_alignment(
    environment,
    rollback,
    risk_level
):

    if (
        environment == "Production"
        and rollback == "No"
    ):

        return risk_level in [
            "High",
            "Critical"
        ]

    return True