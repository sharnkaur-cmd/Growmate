
"""API endpoints for GrowMate's Margin-Safe Offer Engine."""

from flask import Blueprint, current_app, jsonify, request
from pydantic import ValidationError

from app.models.offer import OfferRequest
from app.repositories.product_repository import ProductRepository
from app.routes.business_profile import (
    get_current_business_id,
    validate_csrf_token,
)
from app.services.firestore import get_firestore_client
from app.services.offer_engine import calculate_offer

offers_bp = Blueprint("offers", __name__, url_prefix="/api/offers")


@offers_bp.post("/calculate")
def calculate_product_offer():
    """Calculate discount safety using a saved product's actual prices."""

    if not validate_csrf_token():
        return jsonify({"error": "Invalid or missing CSRF token."}), 403

    if not request.is_json:
        return jsonify({"error": "JSON request body required."}), 415

    try:
        offer_request = OfferRequest.model_validate(
            request.get_json(silent=True)
        )
    except ValidationError as error:
        return jsonify({
            "error": "Invalid offer details.",
            "details": error.errors(include_input=False),
        }), 400

    try:
        business_id = get_current_business_id()

        repository = ProductRepository(get_firestore_client())
        products = repository.get_all(business_id)

        product = next(
            (
                item for item in products
                if item.get("id") == offer_request.product_id
            ),
            None,
        )

        if product is None:
            return jsonify({"error": "Product not found."}), 404

        result = calculate_offer(
            selling_price=float(product["selling_price"]),
            cost_price=float(product["cost_price"]),
            discount_percent=offer_request.discount_percent,
            minimum_profit_margin=offer_request.minimum_profit_margin,
        )

        result["product_id"] = offer_request.product_id
        result["product_name"] = product["name"]

        return jsonify({"result": result}), 200

    except (KeyError, TypeError, ValueError):
        return jsonify({
            "error": "Product pricing information is invalid."
        }), 400

    except RuntimeError:
        current_app.logger.exception(
            "Offer calculation storage is unavailable."
        )
        return jsonify({
            "error": "Unable to access product pricing right now."
        }), 503
