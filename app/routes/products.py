
"""API endpoints for managing business products and services."""

from hmac import compare_digest

from flask import Blueprint, current_app, jsonify, request, session
from pydantic import ValidationError

from app.models.product import Product
from app.repositories.product_repository import ProductRepository
from app.routes.business_profile import get_current_business_id
from app.services.firestore import get_firestore_client

products_bp = Blueprint(
    "products",
    __name__,
    url_prefix="/api/products",
)


def verify_csrf_token():
    """Verify the CSRF token for write operations."""
    expected_token = session.get("csrf_token", "")
    supplied_token = request.headers.get("X-CSRF-Token", "")

    return bool(expected_token) and compare_digest(
        expected_token,
        supplied_token,
    )


@products_bp.route("", methods=["GET", "POST"])
def manage_products():
    """Retrieve or add products for the current business."""
    business_id = get_current_business_id()

    if request.method == "POST" and not verify_csrf_token():
        return jsonify({"error": "Invalid or missing CSRF token."}), 403

    try:
        repository = ProductRepository(get_firestore_client())

        if request.method == "GET":
            products = repository.get_all(business_id)
            return jsonify({"products": products}), 200

        if not request.is_json:
            return jsonify({
                "error": "Send product details using JSON."
            }), 415

        product_data = request.get_json(silent=True)

        if not isinstance(product_data, dict):
            return jsonify({
                "error": "A valid JSON object is required."
            }), 400

        product = Product.model_validate(product_data)
        product_id = repository.add(business_id, product)

        return jsonify({
            "message": "Product added successfully.",
            "product_id": product_id,
            "product": product.model_dump(),
        }), 201

    except ValidationError as error:
        return jsonify({
            "error": "Please check your product details.",
            "details": error.errors(include_input=False),
        }), 400

    except Exception:
        current_app.logger.exception(
            "Product storage operation failed."
        )
        return jsonify({
            "error": "Product storage is currently unavailable."
        }), 503


@products_bp.route("/<product_id>", methods=["PUT", "DELETE"])
def modify_product(product_id):
    """Update or delete a product owned by the current business."""
    if not verify_csrf_token():
        return jsonify({"error": "Invalid or missing CSRF token."}), 403

    business_id = get_current_business_id()

    try:
        repository = ProductRepository(get_firestore_client())

        if request.method == "PUT":
            if not request.is_json:
                return jsonify({
                    "error": "Send product details using JSON."
                }), 415

            product_data = request.get_json(silent=True)

            if not isinstance(product_data, dict):
                return jsonify({
                    "error": "A valid JSON object is required."
                }), 400

            product = Product.model_validate(product_data)

            updated = repository.update(
                business_id,
                product_id,
                product,
            )

            if not updated:
                return jsonify({"error": "Product not found."}), 404

            return jsonify({
                "message": "Product updated successfully.",
                "product": product.model_dump(),
            }), 200

        deleted = repository.delete(business_id, product_id)

        if not deleted:
            return jsonify({"error": "Product not found."}), 404

        return jsonify({
            "message": "Product deleted successfully."
        }), 200

    except ValidationError as error:
        return jsonify({
            "error": "Please check your product details.",
            "details": error.errors(include_input=False),
        }), 400

    except Exception:
        current_app.logger.exception(
            "Product modification operation failed."
        )
        return jsonify({
            "error": "Product storage is currently unavailable."
        }), 503
