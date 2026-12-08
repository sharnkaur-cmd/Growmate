
"""Tests for the Business Profile Firestore repository."""

from unittest.mock import MagicMock

import pytest

from app.models.business_profile import BusinessProfile
from app.repositories.business_profile_repository import (
    BusinessProfileRepository,
)


@pytest.fixture
def firestore_client():
    """Create a mocked Firestore client for isolated tests."""
    return MagicMock()


@pytest.fixture
def repository(firestore_client):
    """Create a repository using the mocked client."""
    return BusinessProfileRepository(firestore_client)


@pytest.fixture
def profile():
    """Create test-only profile input."""
    return BusinessProfile(
        business_name="Test Business",
        business_type="Retail Shop",
        city="Test City",
        target_audience="Local shoppers",
    )


def test_save_profile(repository, firestore_client, profile):
    """Saving should write the validated profile to Firestore."""
    repository.save("business-123", profile)

    firestore_client.collection.assert_called_once_with(
        "business_profiles"
    )

    document = (
        firestore_client.collection.return_value
        .document.return_value
    )

    document.set.assert_called_once_with(
        profile.model_dump(),
        merge=True,
    )


def test_get_existing_profile(repository, firestore_client, profile):
    """An existing Firestore document should become a profile."""
    document = (
        firestore_client.collection.return_value
        .document.return_value
    )
    snapshot = document.get.return_value
    snapshot.exists = True
    snapshot.to_dict.return_value = profile.model_dump()

    result = repository.get("business-123")

    assert result == profile


def test_get_missing_profile(repository, firestore_client):
    """A missing Firestore document should return None."""
    document = (
        firestore_client.collection.return_value
        .document.return_value
    )
    document.get.return_value.exists = False

    assert repository.get("business-123") is None


@pytest.mark.parametrize("business_id", ["", "   ", "folder/business"])
def test_invalid_business_id_is_rejected(repository, business_id):
    """Invalid IDs should be rejected before accessing Firestore."""
    with pytest.raises(ValueError):
        repository.get(business_id)
