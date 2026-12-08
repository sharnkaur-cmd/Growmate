
"""API endpoints for managing and segmenting business customers."""

from hmac import compare_digest

from flask import Blueprint, current_app, jsonify, request, session
from pydantic import ValidationError

from app.models.customer import Customer
from app.repositories.customer_repository import CustomerRepository
from app.routes.business_profile import get_current_business_id
from app.services.customer_segmentation import segment_customers
from app.services.firestore import get_firestore_client

customers_bp = Blueprint(
    "customers",
    __name__,
    url_prefix="/api/customers",
)


def verify_csrf_token():
    """Verify CSRF token for write operations."""
    expected_token = session.get("csrf_token", "")
    supplied_token = request.headers.get("X-CSRF-Token", "")

    return bool(expected_token) and compare_digest(
        expected_token,
        supplied_token,
    )


@customers_bp.route("", methods=["GET", "POST"])
def manage_customers():
    """Retrieve or add customers."""
    business_id = get_current_business_id()

    if request.method == "POST" and not verify_csrf_token():
        return jsonify({"error": "Invalid or missing CSRF token."}), 403

    try:
        repository = CustomerRepository(get_firestore_client())

        if request.method == "GET":
            customers = repository.get_all(business_id)
            return jsonify({"customers": customers}), 200

        if not request.is_json:
            return jsonify({
                "error": "Send customer details using JSON."
            }), 415

        customer_data = request.get_json(silent=True)

        if not isinstance(customer_data, dict):
            return jsonify({
                "error": "A valid JSON object is required."
            }), 400

        customer = Customer.model_validate(customer_data)
        customer_id = repository.add(business_id, customer)

        return jsonify({
            "message": "Customer added successfully.",
            "customer_id": customer_id,
            "customer": customer.model_dump(mode="json"),
        }), 201

    except ValidationError as error:
        return jsonify({
            "error": "Please check your customer details.",
            "details": error.errors(include_input=False),
        }), 400

    except Exception:
        current_app.logger.exception(
            "Customer storage operation failed."
        )
        return jsonify({
            "error": "Customer storage is currently unavailable."
        }), 503


@customers_bp.route("/segments", methods=["GET"])
def get_customer_segments():
    """Calculate RFM segments from the current business's customers."""
    business_id = get_current_business_id()

    try:
        repository = CustomerRepository(get_firestore_client())
        customers = repository.get_all(business_id)

        result = segment_customers(customers)

        return jsonify(result), 200

    except Exception:
        current_app.logger.exception(
            "Customer segmentation failed."
        )
        return jsonify({
            "error": "Customer segmentation is currently unavailable."
        }), 503


@customers_bp.route("/<customer_id>", methods=["PUT", "DELETE"])
def modify_customer(customer_id):
    """Update or delete a customer owned by the current business."""
    if not verify_csrf_token():
        return jsonify({"error": "Invalid or missing CSRF token."}), 403

    business_id = get_current_business_id()

    try:
        repository = CustomerRepository(get_firestore_client())

        if request.method == "PUT":
            if not request.is_json:
                return jsonify({
                    "error": "Send customer details using JSON."
                }), 415

            customer_data = request.get_json(silent=True)

            if not isinstance(customer_data, dict):
                return jsonify({
                    "error": "A valid JSON object is required."
                }), 400

            customer = Customer.model_validate(customer_data)

            updated = repository.update(
                business_id,
                customer_id,
                customer,
            )

            if not updated:
                return jsonify({"error": "Customer not found."}), 404

            return jsonify({
                "message": "Customer updated successfully.",
                "customer": customer.model_dump(mode="json"),
            }), 200

        deleted = repository.delete(business_id, customer_id)

        if not deleted:
            return jsonify({"error": "Customer not found."}), 404

        return jsonify({
            "message": "Customer deleted successfully."
        }), 200

    except ValidationError as error:
        return jsonify({
            "error": "Please check your customer details.",
            "details": error.errors(include_input=False),
        }), 400

    except Exception:
        current_app.logger.exception(
            "Customer modification operation failed."
        )
        return jsonify({
            "error": "Customer storage is currently unavailable."
        }), 503
