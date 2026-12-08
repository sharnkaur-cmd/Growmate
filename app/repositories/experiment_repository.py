
"""Firestore repository for Campaign Experiment Lab."""

from app.services.firestore import get_firestore_client


class ExperimentRepository:
    """Manage business-owned marketing experiments in Firestore."""

    def __init__(self, db=None):
        self.db = db or get_firestore_client()
        self.collection = self.db.collection("experiments")

    def add(self, business_id: str, experiment) -> dict:
        """Save a new experiment."""

        data = experiment.model_dump(mode="json")
        data["business_id"] = business_id

        document_ref = self.collection.document()
        document_ref.set(data)

        return {
            "id": document_ref.id,
            **data,
        }

    def get_all(self, business_id: str) -> list:
        """Retrieve all experiments belonging to a business."""

        documents = (
            self.collection
            .where("business_id", "==", business_id)
            .stream()
        )

        return [
            {
                "id": document.id,
                **document.to_dict(),
            }
            for document in documents
        ]

    def get_by_id(self, business_id: str, experiment_id: str):
        """Retrieve one experiment after checking ownership."""

        document = self.collection.document(experiment_id).get()

        if not document.exists:
            return None

        data = document.to_dict()

        if data.get("business_id") != business_id:
            return None

        return {
            "id": document.id,
            **data,
        }

    def update(
        self,
        business_id: str,
        experiment_id: str,
        experiment,
    ):
        """Update an existing business-owned experiment."""

        existing = self.get_by_id(business_id, experiment_id)

        if existing is None:
            return None

        data = experiment.model_dump(mode="json")
        data["business_id"] = business_id

        self.collection.document(experiment_id).update(data)

        return {
            "id": experiment_id,
            **data,
        }

    def delete(self, business_id: str, experiment_id: str) -> bool:
        """Delete an experiment only if it belongs to the business."""

        existing = self.get_by_id(business_id, experiment_id)

        if existing is None:
            return False

        self.collection.document(experiment_id).delete()
        return True
