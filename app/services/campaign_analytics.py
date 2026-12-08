
"""Calculate campaign analytics from actual recorded results."""


def calculate_campaign_analytics(results: list[dict]) -> dict:
    """Calculate overall and individual campaign performance."""

    total_spend = sum(float(item.get("spend", 0)) for item in results)
    total_impressions = sum(int(item.get("impressions", 0)) for item in results)
    total_reach = sum(int(item.get("reach", 0)) for item in results)
    total_clicks = sum(int(item.get("clicks", 0)) for item in results)
    total_conversions = sum(int(item.get("conversions", 0)) for item in results)
    total_revenue = sum(float(item.get("revenue", 0)) for item in results)

    ctr = (
        round(total_clicks / total_impressions * 100, 2)
        if total_impressions > 0 else None
    )

    conversion_rate = (
        round(total_conversions / total_clicks * 100, 2)
        if total_clicks > 0 else None
    )

    roas = (
        round(total_revenue / total_spend, 2)
        if total_spend > 0 else None
    )

    campaign_metrics = []

    for item in results:
        impressions = int(item.get("impressions", 0))
        clicks = int(item.get("clicks", 0))
        conversions = int(item.get("conversions", 0))
        spend = float(item.get("spend", 0))
        revenue = float(item.get("revenue", 0))

        campaign_metrics.append({
            "campaign_id": item.get("campaign_id"),
            "campaign_name": item.get("campaign_name", "Campaign"),
            "spend": round(spend, 2),
            "impressions": impressions,
            "reach": int(item.get("reach", 0)),
            "clicks": clicks,
            "conversions": conversions,
            "revenue": round(revenue, 2),
            "ctr": round(clicks / impressions * 100, 2) if impressions else None,
            "conversion_rate": (
                round(conversions / clicks * 100, 2) if clicks else None
            ),
            "roas": round(revenue / spend, 2) if spend else None,
        })

    return {
        "campaign_count": len(results),
        "total_spend": round(total_spend, 2),
        "total_impressions": total_impressions,
        "total_reach": total_reach,
        "total_clicks": total_clicks,
        "total_conversions": total_conversions,
        "total_revenue": round(total_revenue, 2),
        "ctr": ctr,
        "conversion_rate": conversion_rate,
        "roas": roas,
        "campaigns": campaign_metrics,
        "message": (
            "Analytics calculated from recorded campaign results."
            if results
            else "No campaign results have been recorded yet."
        ),
    }
