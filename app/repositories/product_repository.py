
"""Firestore repository for business products and services."""

from app.models.product import Product


class ProductRepository:
    """Manage products belonging to individual businesses."""

    COLLECTION = "products"

    def __init__(self, client):
        self.client = client

    def add(self, business_id: str, product: Product) -> str:
        """Add a product and return its Firestore document ID."""
        self._validate_business_id(business_id)

        document = (
            self.client.collection(self.COLLECTION)
            .document()
        )

        document.set({
            **product.model_dump(),
            "business_id": business_id,
        })

        return document.id

    def get_all(self, business_id: str) -> list[dict]:
        """Return products belonging only to the given business."""
        self._validate_business_id(business_id)

        documents = (
            self.client.collection(self.COLLECTION)
            .where("business_id", "==", business_id)
            .stream()
        )

        products = []

        for document in documents:
            product_data = document.to_dict()
            product_data["id"] = document.id
            products.append(product_data)

        return products

    def update(
        self,
        business_id: str,
        product_id: str,
        product: Product,
    ) -> bool:
        """Update a product only if it belongs to this business."""
        document = self._get_owned_document(
            business_id,
            product_id,
        )

        if document is None:
            return False

        document.update(product.model_dump())
        return True

    def delete(self, business_id: str, product_id: str) -> bool:
        """Delete a product only if it belongs to this business."""
        document = self._get_owned_document(
            business_id,
            product_id,
        )

        if document is None:
            return False

        document.delete()
        return True

    def _get_owned_document(self, business_id: str, product_id: str):
        """Find a product while verifying its business ownership."""
        self._validate_business_id(business_id)

        if (
            not isinstance(product_id, str)
            or not product_id.strip()
            or "/" in product_id
        ):
            raise ValueError("A valid product ID is required.")

        document = (
            self.client.collection(self.COLLECTION)
            .document(product_id)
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
