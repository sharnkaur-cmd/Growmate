
"""Protected API endpoints for business profile management."""

import secrets
from hmac import compare_digest

from flask import Blueprint, current_app, jsonify, request, session
from pydantic import ValidationError

from app.models.business_profile import BusinessProfile
from app.repositories.business_profile_repository import (
    BusinessProfileRepository,
)
from app.services.firestore import get_firestore_client

business_profile_bp = Blueprint(
    "business_profile",
    __name__,
    url_prefix="/api",
)


def get_current_business_id() -> str:
    """Get or create a private business ID for this browser session."""
    if "business_id" not in session:
        session["business_id"] = secrets.token_urlsafe(24)

    return session["business_id"]


def validate_csrf_token() -> bool:
    """Validate the CSRF token supplied with an API request."""
    expected_token = session.get("csrf_token", "")
    supplied_token = request.headers.get("X-CSRF-Token", "")

    return bool(
        expected_token
        and supplied_token
        and compare_digest(expected_token, supplied_token)
    )


@business_profile_bp.get("/csrf-token")
def get_csrf_token():
    """Create or return the CSRF token for the current session."""
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_urlsafe(32)

    return jsonify({"csrf_token": session["csrf_token"]})


@business_profile_bp.route("/business-profile", methods=["GET", "POST"])
def business_profile():
    """Retrieve or save the current business owner's profile."""
    business_id = get_current_business_id()

    if request.method == "POST" and not validate_csrf_token():
        return jsonify({"error": "Invalid or missing CSRF token."}), 403

    try:
        repository = BusinessProfileRepository(get_firestore_client())

        if request.method == "GET":
            profile = repository.get(business_id)

            if profile is None:
                return jsonify({
                    "message": "No business profile has been created yet."
                }), 404

            return jsonify(profile.model_dump()), 200

        if not request.is_json:
            return jsonify({
                "error": "Send profile details using JSON."
            }), 415

        profile_data = request.get_json(silent=True)

        if not isinstance(profile_data, dict):
            return jsonify({
                "error": "A valid JSON object is required."
            }), 400

        profile = BusinessProfile.model_validate(profile_data)
        repository.save(business_id, profile)

        return jsonify({
            "message": "Business profile saved successfully.",
            "profile": profile.model_dump(),
        }), 201

    except ValidationError as error:
        return jsonify({
            "error": "Please check your business profile details.",
            "details": error.errors(include_input=False),
        }), 400

    except RuntimeError:
        current_app.logger.exception(
            "Business profile storage is unavailable."
        )
        return jsonify({
            "error": "Business profile storage is currently unavailable."
        }), 503
