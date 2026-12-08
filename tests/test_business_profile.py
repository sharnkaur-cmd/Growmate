
"""Tests for business profile validation."""

import pytest
from pydantic import ValidationError

from app.models.business_profile import BusinessProfile


def test_valid_business_profile():
    """A complete profile should pass validation."""
    profile = BusinessProfile(
        business_name="Test Business",
        business_type="Retail Shop",
        city="Test City",
        target_audience="Local shoppers",
    )

    assert profile.business_name == "Test Business"
    


def test_business_name_cannot_be_blank():
    """A business name containing only spaces should be rejected."""
    with pytest.raises(ValidationError):
        BusinessProfile(
            business_name="   ",
            business_type="Retail Shop",
            city="Test City",
            target_audience="Local shoppers",
        )


def test_business_name_cannot_be_too_long():
    """Business names must not exceed 100 characters."""
    with pytest.raises(ValidationError):
        BusinessProfile(
            business_name="A" * 101,
            business_type="Retail Shop",
            city="Test City",
            target_audience="Local shoppers",
        )


def test_missing_required_field_is_rejected():
    """A profile without a city should be rejected."""
    with pytest.raises(ValidationError):
        BusinessProfile(
            business_name="Test Business",
            business_type="Retail Shop",
            target_audience="Local shoppers",
        )
