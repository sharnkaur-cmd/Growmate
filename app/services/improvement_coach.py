
"""Prepare actual campaign performance data for the AI Improvement Coach."""


def calculate_campaign_metrics(result: dict) -> dict:
    """Calculate performance metrics from one saved campaign result."""

    spend = float(result.get("spend", 0))
    revenue = float(result.get("revenue", 0))
    impressions = int(result.get("impressions", 0))
    clicks = int(result.get("clicks", 0))
    conversions = int(result.get("conversions", 0))

    ctr = (
        (clicks / impressions) * 100
        if impressions > 0
        else None
    )

    conversion_rate = (
        (conversions / clicks) * 100
        if clicks > 0
        else None
    )

    roas = (
        revenue / spend
        if spend > 0
        else None
    )

    return {
        "spend": round(spend, 2),
        "revenue": round(revenue, 2),
        "impressions": impressions,
        "reach": int(result.get("reach", 0)),
        "clicks": clicks,
        "conversions": conversions,
        "ctr": round(ctr, 2) if ctr is not None else None,
        "conversion_rate": (
            round(conversion_rate, 2)
            if conversion_rate is not None
            else None
        ),
        "roas": round(roas, 2) if roas is not None else None,
    }


def build_improvement_prompt(campaign: dict, result: dict) -> str:
    """Build an evidence-based prompt for Gemini."""

    metrics = calculate_campaign_metrics(result)

    return f"""
You are GrowMate AI, a practical marketing advisor for small businesses.

Analyse this campaign using only the supplied campaign details
and actual recorded performance metrics.

CAMPAIGN DETAILS
Campaign: {campaign.get("campaign_name", "Not available")}
Objective: {campaign.get("objective", "Not available")}
Platform: {campaign.get("platform", "Not available")}
Target group: {campaign.get("target_group", "Not available")}
Planned budget: ₹{campaign.get("budget", "Not available")}
Duration: {campaign.get("duration_days", "Not available")} days

ACTUAL RECORDED RESULTS
Spend: ₹{metrics["spend"]}
Revenue: ₹{metrics["revenue"]}
Reach: {metrics["reach"]}
Impressions: {metrics["impressions"]}
Clicks: {metrics["clicks"]}
Conversions: {metrics["conversions"]}
CTR: {metrics["ctr"] if metrics["ctr"] is not None else "Unavailable"}
Conversion rate: {
    metrics["conversion_rate"]
    if metrics["conversion_rate"] is not None
    else "Unavailable"
}
ROAS: {metrics["roas"] if metrics["roas"] is not None else "Unavailable"}

INSTRUCTIONS
1. Explain what the recorded results indicate.
2. Identify strengths and areas needing improvement.
3. Give three practical recommendations.
4. Suggest what to test in the next campaign.
5. Do not invent missing metrics or claim unsupported causes.
6. If a metric is unavailable, clearly say so.
7. Keep advice simple and useful for a small business.
"""
