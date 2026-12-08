
"""Firestore repository for GrowMate customers."""

from app.models.customer import Customer


class CustomerRepository:
    """Manage customers belonging to individual businesses."""

    COLLECTION = "customers"

    def __init__(self, client):
        self.client = client

    def add(self, business_id: str, customer: Customer) -> str:
        """Save a customer and return its document ID."""
        self._validate_business_id(business_id)

        document = self.client.collection(
            self.COLLECTION
        ).document()

        document.set({
            **customer.model_dump(),
            "business_id": business_id,
        })

        return document.id

    def get_all(self, business_id: str) -> list[dict]:
        """Get customers belonging to one business."""
        self._validate_business_id(business_id)

        documents = (
            self.client.collection(self.COLLECTION)
            .where("business_id", "==", business_id)
            .stream()
        )

        customers = []

        for document in documents:
            data = document.to_dict()
            data["id"] = document.id
            customers.append(data)

        return customers

    def update(
        self,
        business_id: str,
        customer_id: str,
        customer: Customer,
    ) -> bool:
        """Update a customer only if it belongs to this business."""
        document = self._get_owned_document(
            business_id,
            customer_id,
        )

        if document is None:
            return False

        document.update(customer.model_dump())
        return True

    def delete(self, business_id: str, customer_id: str) -> bool:
        """Delete a customer only if it belongs to this business."""
        document = self._get_owned_document(
            business_id,
            customer_id,
        )

        if document is None:
            return False

        document.delete()
        return True

    def _get_owned_document(self, business_id: str, customer_id: str):
        """Find a customer and verify business ownership."""
        self._validate_business_id(business_id)

        if (
            not isinstance(customer_id, str)
            or not customer_id.strip()
            or "/" in customer_id
        ):
            raise ValueError("A valid customer ID is required.")

        document = (
            self.client.collection(self.COLLECTION)
            .document(customer_id)
        )

        snapshot = document.get()

        if not snapshot.exists:
            return None

        if snapshot.to_dict().get("business_id") != business_id:
            return None

        return document

    @staticmethod
    def _validate_business_id(business_id: str) -> None:
        """Reject invalid business IDs."""
        if (
            not isinstance(business_id, str)
            or not business_id.strip()
            or "/" in business_id
        ):
            raise ValueError("A valid business ID is required.")
