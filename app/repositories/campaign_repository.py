
"""Firestore repository for GrowMate marketing campaigns."""


class CampaignRepository:
    """Handles campaign storage and retrieval."""

    COLLECTION = "campaigns"

    def __init__(self, firestore_client):
        self.collection = firestore_client.collection(self.COLLECTION)

    def add(self, business_id: str, campaign_data: dict) -> str:
        """Save a campaign and return its document ID."""
        document = {
            **campaign_data,
            "business_id": business_id,
        }

        document_ref = self.collection.document()
        document_ref.set(document)

        return document_ref.id

    def get_all(self, business_id: str) -> list[dict]:
        """Return campaigns belonging to one business."""
        documents = (
            self.collection
            .where("business_id", "==", business_id)
            .stream()
        )

        campaigns = []

        for document in documents:
            campaign = document.to_dict()
            campaign["id"] = document.id
            campaigns.append(campaign)

        return campaigns

    def get_by_id(self, business_id: str, campaign_id: str) -> dict | None:
        """Return a campaign only if it belongs to the business."""
        document = self.collection.document(campaign_id).get()

        if not document.exists:
            return None

        campaign = document.to_dict()

        if campaign.get("business_id") != business_id:
            return None

        campaign["id"] = document.id
        return campaign

    def delete(self, business_id: str, campaign_id: str) -> bool:
        """Delete a campaign only if it belongs to the business."""
        document_ref = self.collection.document(campaign_id)
        document = document_ref.get()

        if not document.exists:
            return False

        if document.to_dict().get("business_id") != business_id:
            return False

        document_ref.delete()
        return True
