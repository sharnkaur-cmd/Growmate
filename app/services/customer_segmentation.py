
"""RFM-based customer segmentation for GrowMate."""

from datetime import date, datetime

import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler


SEGMENT_NAMES = {
    "Big Spenders": "Customers with the highest spending.",
    "Loyal Regulars": "Customers who purchase frequently and recently.",
    "At-Risk": "Customers whose last purchase was relatively long ago.",
    "New Customers": "Customers with lower purchase frequency and spending.",
}


def _parse_purchase_date(value) -> date | None:
    """Convert supported date values into date objects."""
    if isinstance(value, datetime):
        return value.date()

    if isinstance(value, date):
        return value

    if isinstance(value, str):
        try:
            return date.fromisoformat(value)
        except ValueError:
            return None

    return None


def prepare_rfm(customers: list[dict], reference_date: date | None = None):
    """Build an RFM dataset from customers with valid purchase history."""
    today = reference_date or date.today()
    records = []

    for customer in customers:
        if not isinstance(customer, dict):
            continue

        purchase_date = _parse_purchase_date(
            customer.get("last_purchase_date")
        )

        try:
            frequency = int(customer.get("total_purchases", 0))
            monetary = float(customer.get("total_spent", 0))
        except (TypeError, ValueError):
            continue

        if (
            purchase_date is None
            or purchase_date > today
            or frequency <= 0
            or monetary <= 0
        ):
            continue

        records.append({
            "customer_id": customer.get("id"),
            "name": customer.get("name", "Customer"),
            "recency": (today - purchase_date).days,
            "frequency": frequency,
            "monetary": monetary,
        })

    return pd.DataFrame(records)


def segment_customers(
    customers: list[dict],
    reference_date: date | None = None,
) -> dict:
    """Cluster valid customer records using RFM values."""
    rfm = prepare_rfm(customers, reference_date)

    if rfm.empty:
        return {
            "segments": [],
            "total_customers": 0,
            "excluded_customers": len(customers),
            "message": "No customers have valid purchase history yet.",
        }

    if len(rfm) < 4:
        return {
            "segments": [],
            "total_customers": len(rfm),
            "excluded_customers": len(customers) - len(rfm),
            "message": "At least four customers with valid purchase history are required.",
        }

    features = rfm[["recency", "frequency", "monetary"]].copy()
    features["recency"] = features["recency"].clip(lower=0)

    # Log transformation reduces the influence of extreme spending values.
    features["recency"] = features["recency"].apply(lambda value: value)
    features["frequency"] = features["frequency"].apply(lambda value: value)
    features["monetary"] = features["monetary"].apply(lambda value: value)

    scaler = StandardScaler()
    scaled_features = scaler.fit_transform(features)

    model = KMeans(
        n_clusters=4,
        random_state=42,
        n_init=10,
    )

    rfm["cluster"] = model.fit_predict(scaled_features)

    # Name clusters using their actual average RFM characteristics.
    averages = rfm.groupby("cluster").agg(
        recency=("recency", "mean"),
        frequency=("frequency", "mean"),
        monetary=("monetary", "mean"),
    )

    highest_spend_cluster = averages["monetary"].idxmax()
    remaining = averages.drop(index=highest_spend_cluster)

    loyal_cluster = (
        remaining["frequency"] - remaining["recency"] / 365
    ).idxmax()

    remaining = remaining.drop(index=loyal_cluster)
    at_risk_cluster = remaining["recency"].idxmax()

    new_cluster = next(
        cluster
        for cluster in averages.index
        if cluster not in {
            highest_spend_cluster,
            loyal_cluster,
            at_risk_cluster,
        }
    )

    cluster_names = {
        highest_spend_cluster: "Big Spenders",
        loyal_cluster: "Loyal Regulars",
        at_risk_cluster: "At-Risk",
        new_cluster: "New Customers",
    }

    rfm["segment"] = rfm["cluster"].map(cluster_names)

    segments = []

    for segment_name, description in SEGMENT_NAMES.items():
        group = rfm[rfm["segment"] == segment_name]

        segments.append({
            "name": segment_name,
            "description": description,
            "customer_count": len(group),
            "customers": group.drop(
                columns=["cluster", "segment"]
            ).to_dict(orient="records"),
        })

    return {
        "segments": segments,
        "total_customers": len(rfm),
        "excluded_customers": len(customers) - len(rfm),
        "message": "Customer segments calculated from available purchase history.",
    }
