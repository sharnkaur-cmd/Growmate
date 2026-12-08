
"""API routes for GrowMate Business Model."""

from flask import Blueprint, jsonify, request
from pydantic import ValidationError

from app.models.business_model import BusinessModel
from app.repositories.business_model_repository import (
    BusinessModelRepository,
)
from app.routes.business_profile import (
    get_current_business_id,
    validate_csrf_token,
)
from app.services.firestore import get_firestore_client


business_model_bp = Blueprint(
    "business_model",
    __name__,
    url_prefix="/api/business-model",
)


def get_repository():
    """Create a business model repository."""
    return BusinessModelRepository(get_firestore_client())


@business_model_bp.route("", methods=["GET"])
def get_business_model():
    """Retrieve the current business's saved business model."""
    try:
        business_id = get_current_business_id()
        business_model = get_repository().get_by_business_id(
            business_id
        )

        if business_model is None:
            return jsonify({
                "message": "No business model has been saved yet."
            }), 404

        return jsonify(business_model), 200

    except Exception:
        return jsonify({
            "error": "Unable to load business model."
        }), 500


@business_model_bp.route("", methods=["POST"])
def save_business_model():
    """Validate and save or update a business model."""
    if not validate_csrf_token():
        return jsonify({
            "error": "Invalid or missing CSRF token."
        }), 403

    if not request.is_json:
        return jsonify({
            "error": "JSON request body required."
        }), 415

    try:
        business_model = BusinessModel.model_validate(
            request.get_json()
        )
    except ValidationError as error:
        return jsonify({
            "error": "Invalid business model details.",
            "details": error.errors(include_input=False),
        }), 400

    try:
        business_id = get_current_business_id()
        repository = get_repository()

        existing_model = repository.get_by_business_id(
            business_id
        )

        model_data = business_model.model_dump()

        if existing_model:
            repository.update(business_id, model_data)

            return jsonify({
                "message": "Business model updated successfully."
            }), 200

        model_id = repository.add(
            business_id,
            model_data,
        )

        return jsonify({
            "message": "Business model saved successfully.",
            "business_model_id": model_id,
        }), 201

    except Exception:
        return jsonify({
            "error": "Unable to save business model."
        }), 500
