
"""Firestore repository for GrowMate business models."""


class BusinessModelRepository:
    """Handles business model storage and retrieval."""

    COLLECTION = "business_models"

    def __init__(self, firestore_client):
        self.collection = firestore_client.collection(self.COLLECTION)

    def add(self, business_id: str, business_model_data: dict) -> str:
        """Save a business model and return its document ID."""
        document = {
            **business_model_data,
            "business_id": business_id,
        }

        document_ref = self.collection.document()
        document_ref.set(document)

        return document_ref.id

    def get_by_business_id(self, business_id: str) -> dict | None:
        """Return the business model belonging to one business."""
        documents = (
            self.collection
            .where("business_id", "==", business_id)
            .limit(1)
            .stream()
        )

        for document in documents:
            business_model = document.to_dict()
            business_model["id"] = document.id
            return business_model

        return None

    def update(self, business_id: str, business_model_data: dict) -> bool:
        """Update the existing business model for a business."""
        existing_model = self.get_by_business_id(business_id)

        if not existing_model:
            return False

        document_id = existing_model["id"]

        self.collection.document(document_id).update(
            business_model_data
        )

        return True
