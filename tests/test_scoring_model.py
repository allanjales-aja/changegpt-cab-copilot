def validate_scoring_model(
    score,
    expected_min,
    expected_max
):

    return (
        expected_min
        <= score
        <= expected_max
    )