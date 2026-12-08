
"""Firestore repository for real business profile records."""

from app.models.business_profile import BusinessProfile


class BusinessProfileRepository:
    """Save and retrieve business profiles from Firestore."""

    def __init__(self, client):
        """Receive an existing Firestore client."""
        self.client = client

    def save(self, business_id: str, profile: BusinessProfile) -> None:
        """Save a profile under its business ID."""
        self._validate_business_id(business_id)

        document = (
            self.client.collection("business_profiles")
            .document(business_id)
        )

        document.set(profile.model_dump(), merge=True)

    def get(self, business_id: str) -> BusinessProfile | None:
        """Retrieve a profile, or return None if it does not exist."""
        self._validate_business_id(business_id)

        document = (
            self.client.collection("business_profiles")
            .document(business_id)
            .get()
        )

        if not document.exists:
            return None

        return BusinessProfile.model_validate(document.to_dict())

    @staticmethod
    def _validate_business_id(business_id: str) -> None:
        """Reject empty or invalid Firestore document IDs."""
        if (
            not isinstance(business_id, str)
            or not business_id.strip()
            or "/" in business_id
        ):
            raise ValueError("A valid business ID is required.")
