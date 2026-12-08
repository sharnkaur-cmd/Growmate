
"""Firestore repository for actual campaign performance results."""


class CampaignResultRepository:
    """Stores and retrieves campaign results for each business."""

    COLLECTION = "campaign_results"

    def __init__(self, firestore_client):
        self.collection = firestore_client.collection(self.COLLECTION)

    def add(self, business_id: str, result_data: dict) -> str:
        """Save results and return the new document ID."""

        document_data = {
            **result_data,
            "business_id": business_id,
        }

        document_ref = self.collection.document()
        document_ref.set(document_data)

        return document_ref.id

    def get_all(self, business_id: str) -> list[dict]:
        """Return all results belonging to one business."""

        documents = (
            self.collection
            .where("business_id", "==", business_id)
            .stream()
        )

        results = []

        for document in documents:
            result = document.to_dict()
            result["id"] = document.id
            results.append(result)

        return results

    def get_by_campaign(
        self,
        business_id: str,
        campaign_id: str,
    ) -> dict | None:
        """Find recorded results for a specific campaign."""

        documents = (
            self.collection
            .where("business_id", "==", business_id)
            .where("campaign_id", "==", campaign_id)
            .limit(1)
            .stream()
        )

        for document in documents:
            result = document.to_dict()
            result["id"] = document.id
            return result

        return None
