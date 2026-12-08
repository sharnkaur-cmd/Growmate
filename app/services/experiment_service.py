
"""Business logic for Campaign Experiment Lab."""

from math import isfinite


METRIC_FIELDS = {
    "Clicks": "clicks",
    "Conversions": "conversions",
    "Revenue": "revenue",
    "Engagement": "engagement",
}


def _validate_metric_value(value, field_name: str) -> float:
    """Validate an actual recorded metric value."""

    if isinstance(value, bool) or value is None:
        raise ValueError(f"{field_name} must be a valid number.")

    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{field_name} must be a valid number.") from None

    if not isfinite(number) or number < 0:
        raise ValueError(
            f"{field_name} must be a non-negative finite number."
        )

    return number


def _validate_result_consistency(results: dict, variant: str) -> None:
    """Check that recorded campaign metrics are consistent."""

    clicks = _validate_metric_value(
        results.get("clicks"),
        f"Variation {variant} clicks",
    )
    conversions = _validate_metric_value(
        results.get("conversions"),
        f"Variation {variant} conversions",
    )

    if conversions > clicks:
        raise ValueError(
            f"Variation {variant} conversions cannot exceed clicks."
        )


def compare_variants(
    experiment,
    variant_a_results: dict | None,
    variant_b_results: dict | None,
) -> dict:
    """Compare two variations using their saved actual results."""

    metric = experiment.success_metric
    field_name = METRIC_FIELDS.get(metric)

    if field_name is None:
        raise ValueError("Unsupported experiment success metric.")

    if variant_a_results is None or variant_b_results is None:
        return {
            "status": "insufficient_data",
            "message": (
                "Record actual results for both variations before comparing."
            ),
            "success_metric": metric,
            "variant_a": None,
            "variant_b": None,
            "winner": None,
            "difference": None,
            "percentage_difference": None,
        }

    if not isinstance(variant_a_results, dict):
        raise ValueError("Variation A results must be a valid object.")

    if not isinstance(variant_b_results, dict):
        raise ValueError("Variation B results must be a valid object.")

    _validate_result_consistency(variant_a_results, "A")
    _validate_result_consistency(variant_b_results, "B")

    value_a = _validate_metric_value(
        variant_a_results.get(field_name),
        f"Variation A {metric}",
    )

    value_b = _validate_metric_value(
        variant_b_results.get(field_name),
        f"Variation B {metric}",
    )

    difference = abs(value_a - value_b)

    if value_a == value_b:
        winner = "Tie"
        percentage_difference = 0.0

    elif value_a > value_b:
        winner = "A"
        percentage_difference = (
            difference / value_b * 100 if value_b > 0 else None
        )

    else:
        winner = "B"
        percentage_difference = (
            difference / value_a * 100 if value_a > 0 else None
        )

    return {
        "status": "completed",
        "success_metric": metric,
        "variant_a": {"value": value_a},
        "variant_b": {"value": value_b},
        "difference": round(difference, 2),
        "percentage_difference": (
            round(percentage_difference, 2)
            if percentage_difference is not None
            else None
        ),
        "winner": winner,
        "message": (
            "Both variations performed equally."
            if winner == "Tie"
            else f"Variation {winner} performed better for {metric}."
        ),
        "note": (
            "Percentage improvement is unavailable because "
            "the lower-performing variation recorded zero."
            if percentage_difference is None and winner != "Tie"
            else None
        ),
    }
