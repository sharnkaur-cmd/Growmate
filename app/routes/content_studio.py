
"""API endpoint for generating GrowMate marketing content."""

from hmac import compare_digest

from flask import Blueprint, current_app, jsonify, request, session
from pydantic import ValidationError

from app.models.content_request import ContentRequest
from app.repositories.business_profile_repository import (
    BusinessProfileRepository,
)
from app.routes.business_profile import get_current_business_id
from app.services.content_studio import generate_marketing_content
from app.services.firestore import get_firestore_client

content_studio_bp = Blueprint(
    "content_studio",
    __name__,
    url_prefix="/api/content",
)


@content_studio_bp.post("/generate")
def generate_content():
    """Generate marketing content using submitted business details."""

    expected_token = session.get("csrf_token", "")
    supplied_token = request.headers.get("X-CSRF-Token", "")

    if not expected_token or not compare_digest(
        expected_token, supplied_token
    ):
        return jsonify({"error": "Invalid or missing CSRF token."}), 403

    if not request.is_json:
        return jsonify({
            "error": "Send content details using JSON."
        }), 415

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "A valid JSON object is required."
        }), 400

    try:
        content_request = ContentRequest.model_validate(data)

    except ValidationError as error:
        return jsonify({
            "error": "Please check your content generation details.",
            "details": error.errors(include_input=False),
        }), 400

    try:
        business_id = get_current_business_id()
        repository = BusinessProfileRepository(get_firestore_client())
        profile = repository.get(business_id)

        if profile is None:
            return jsonify({
                "error": "Create your business profile before generating content."
            }), 404

        content = generate_marketing_content(
            business_name=(
                content_request.business_name or profile.business_name
            ),
            business_type=(
                content_request.business_type or profile.business_type
            ),
            product_name=content_request.product_name,
            product_description=content_request.product_description,
            target_audience=(
                content_request.target_audience
                or profile.target_audience
            ),
            platform=content_request.platform,
            language=content_request.language,
            offer=content_request.offer,
        )

        return jsonify({
            "message": "Marketing content generated successfully.",
            "content": content,
        }), 200

    except RuntimeError:
        current_app.logger.exception(
            "Content Studio service is unavailable."
        )
        return jsonify({
            "error": "Marketing content generation is temporarily unavailable."
        }), 503
