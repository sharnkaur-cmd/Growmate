
"""Rule-based budget recommendations for GrowMate."""

OBJECTIVE_WEIGHTS = {
    "Brand Awareness": {
        "Instagram": 0.45,
        "Facebook": 0.35,
        "WhatsApp": 0.20,
    },
    "Sales": {
        "WhatsApp": 0.40,
        "Instagram": 0.35,
        "Facebook": 0.25,
    },
    "Engagement": {
        "Instagram": 0.45,
        "Facebook": 0.35,
        "WhatsApp": 0.20,
    },
    "Lead Generation": {
        "Facebook": 0.40,
        "Instagram": 0.35,
        "WhatsApp": 0.25,
    },
    "Customer Retention": {
        "WhatsApp": 0.50,
        "Facebook": 0.30,
        "Instagram": 0.20,
    },
}


def recommend_budget(
    total_budget: float,
    objective: str,
    target_group: str,
    platforms: list[str],
) -> dict:
    """Allocate a budget using transparent objective-based starting weights."""

    if objective not in OBJECTIVE_WEIGHTS:
        raise ValueError("Unsupported campaign objective.")

    if not platforms or len(platforms) != len(set(platforms)):
        raise ValueError("Select at least one unique platform.")

    weights = OBJECTIVE_WEIGHTS[objective]
    selected_weights = {
        platform: weights[platform]
        for platform in platforms
        if platform in weights
    }

    if len(selected_weights) != len(platforms):
        raise ValueError("One or more platforms are unsupported.")

    total_weight = sum(selected_weights.values())
    allocations = {}
    remaining = round(total_budget, 2)

    for index, (platform, weight) in enumerate(selected_weights.items()):
        if index == len(selected_weights) - 1:
            amount = remaining
        else:
            amount = round(total_budget * weight / total_weight, 2)
            remaining = round(remaining - amount, 2)

        allocations[platform] = amount

    return {
        "total_budget": round(total_budget, 2),
        "objective": objective,
        "target_group": target_group,
        "allocations": allocations,
        "basis": "rule_based_estimate",
        "note": (
            "This is an initial planning estimate based on objective-based "
            "rules. No actual campaign performance data was used."
        ),
    }
