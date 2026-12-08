
"""Tests for GrowMate customer segmentation."""

from datetime import date, timedelta

from app.services.customer_segmentation import (
    prepare_rfm,
    segment_customers,
)


def make_customer(customer_id, days_ago, purchases, spent):
    """Build a customer record with known purchase history."""
    return {
        "id": customer_id,
        "name": f"Customer {customer_id}",
        "last_purchase_date": (
            date(2026, 12, 8) - timedelta(days=days_ago)
        ).isoformat(),
        "total_purchases": purchases,
        "total_spent": spent,
    }


def test_prepare_rfm_calculates_metrics():
    customers = [
        make_customer("1", 10, 5, 2500),
    ]

    result = prepare_rfm(customers, date(2026, 12, 8))

    assert len(result) == 1
    assert result.iloc[0]["recency"] == 10
    assert result.iloc[0]["frequency"] == 5
    assert result.iloc[0]["monetary"] == 2500


def test_prepare_rfm_excludes_missing_purchase_history():
    customers = [
        {
            "id": "1",
            "name": "Customer 1",
            "last_purchase_date": None,
            "total_purchases": 0,
            "total_spent": 0,
        }
    ]

    result = prepare_rfm(customers, date(2026, 12, 8))

    assert result.empty


def test_prepare_rfm_excludes_future_purchase_dates():
    customers = [
        make_customer("1", -5, 3, 1000),
    ]

    result = prepare_rfm(customers, date(2026, 12, 8))

    assert result.empty


def test_segmentation_requires_four_valid_customers():
    customers = [
        make_customer("1", 5, 2, 500),
        make_customer("2", 10, 3, 700),
        make_customer("3", 15, 4, 900),
    ]

    result = segment_customers(customers, date(2026, 12, 8))

    assert result["total_customers"] == 3
    assert result["segments"] == []
    assert "four customers" in result["message"]


def test_segmentation_returns_four_segments():
    customers = [
        make_customer("1", 2, 2, 500),
        make_customer("2", 5, 3, 700),
        make_customer("3", 10, 5, 1200),
        make_customer("4", 20, 8, 2000),
        make_customer("5", 60, 2, 400),
        make_customer("6", 90, 3, 600),
        make_customer("7", 150, 10, 5000),
        make_customer("8", 200, 12, 8000),
    ]

    result = segment_customers(customers, date(2026, 12, 8))

    assert result["total_customers"] == 8
    assert len(result["segments"]) == 4

    names = {segment["name"] for segment in result["segments"]}

    assert names == {
        "Big Spenders",
        "Loyal Regulars",
        "At-Risk",
        "New Customers",
    }


def test_segmentation_excludes_invalid_customers():
    customers = [
        make_customer("1", 2, 2, 500),
        make_customer("2", 5, 3, 700),
        make_customer("3", 10, 5, 1200),
        make_customer("4", 20, 8, 2000),
        make_customer("5", 30, 3, 900),
        {
            "id": "invalid",
            "name": "Invalid Customer",
            "last_purchase_date": None,
            "total_purchases": 0,
            "total_spent": 0,
        },
    ]

    result = segment_customers(customers, date(2026, 12, 8))

    assert result["total_customers"] == 5
    assert result["excluded_customers"] == 1
