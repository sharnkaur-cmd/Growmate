
"""Firestore repository for Campaign Experiment Lab results."""

from app.services.firestore import get_firestore_client


class ExperimentResultRepository:
    """Store and retrieve actual results for experiment variations."""

    COLLECTION = "experiment_results"

    def __init__(self):
        self.db = get_firestore_client()
        self.collection = self.db.collection(self.COLLECTION)

    def save(
        self,
        experiment_id: str,
        business_id: str,
        result,
    ) -> dict:
        """Save or update one variation's recorded results."""
        if result.experiment_id != experiment_id:
            raise ValueError("Experiment ID does not match the result.")

        document_id = f"{business_id}_{experiment_id}_{result.variant}"
        document = self.collection.document(document_id)

        data = result.model_dump(mode="json")
        data["business_id"] = business_id

        document.set(data)

        return {"id": document_id, **data}

    def get_by_experiment(
        self,
        experiment_id: str,
        business_id: str,
    ) -> list[dict]:
        """Return only results belonging to this business and experiment."""
        documents = (
            self.collection
            .where("business_id", "==", business_id)
            .where("experiment_id", "==", experiment_id)
            .stream()
        )

        results = []

        for document in documents:
            results.append({
                "id": document.id,
                **document.to_dict(),
            })

        return results

    def delete_by_experiment(
        self,
        experiment_id: str,
        business_id: str,
    ) -> None:
        """Delete recorded results for a business-owned experiment."""
        results = self.get_by_experiment(experiment_id, business_id)

        for result in results:
            self.collection.document(result["id"]).delete()
