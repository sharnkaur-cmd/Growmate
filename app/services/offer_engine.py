
"""Profit and discount calculations for GrowMate's Offer Engine."""


def calculate_offer(
    selling_price: float,
    cost_price: float,
    discount_percent: float,
    minimum_profit_margin: float,
) -> dict:
    """Calculate discounted price, profit and margin."""

    discounted_price = selling_price * (1 - discount_percent / 100)
    profit = discounted_price - cost_price

    profit_margin = (
        (profit / discounted_price) * 100
        if discounted_price > 0
        else 0
    )

    safe_discount = (
        (1 - cost_price / (selling_price * (1 - minimum_profit_margin / 100)))
        * 100
        if selling_price > 0
        else 0
    )

    safe_discount = max(0, min(99.99, safe_discount))

    is_profitable = profit > 0
    meets_target_margin = profit_margin >= minimum_profit_margin

    if not is_profitable:
        status = "Loss"
    elif not meets_target_margin:
        status = "Below target margin"
    else:
        status = "Safe"

    return {
        "original_price": round(selling_price, 2),
        "cost_price": round(cost_price, 2),
        "discount_percent": round(discount_percent, 2),
        "discounted_price": round(discounted_price, 2),
        "profit": round(profit, 2),
        "profit_margin": round(profit_margin, 2),
        "minimum_profit_margin": round(minimum_profit_margin, 2),
        "maximum_safe_discount": round(safe_discount, 2),
        "is_profitable": is_profitable,
        "meets_target_margin": meets_target_margin,
        "status": status,
    }
