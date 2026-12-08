
"""API routes for GrowMate marketing campaigns."""

from flask import Blueprint, jsonify, request
from pydantic import ValidationError

from app.models.campaign import Campaign
from app.repositories.campaign_repository import CampaignRepository
from app.routes.business_profile import (
    get_current_business_id,
    validate_csrf_token,
)
from app.services.firestore import get_firestore_client

campaigns_bp = Blueprint("campaigns", __name__, url_prefix="/api/campaigns")


def get_repository():
    """Create a campaign repository using the Firestore client."""
    return CampaignRepository(get_firestore_client())


@campaigns_bp.route("", methods=["GET"])
def list_campaigns():
    """List campaigns belonging to the current business."""
    try:
        business_id = get_current_business_id()
        campaigns = get_repository().get_all(business_id)
        return jsonify({"campaigns": campaigns}), 200
    except Exception:
        return jsonify({"error": "Unable to load campaigns."}), 500


@campaigns_bp.route("", methods=["POST"])
def create_campaign():
    """Validate and save a new campaign."""
    if not validate_csrf_token():
        return jsonify({"error": "Invalid or missing CSRF token."}), 403

    if not request.is_json:
        return jsonify({"error": "JSON request body required."}), 415

    try:
        campaign = Campaign.model_validate(request.get_json())
    except ValidationError as error:
        return jsonify({
            "error": "Invalid campaign details.",
            "details": error.errors(include_input=False),
        }), 400

    try:
        business_id = get_current_business_id()
        campaign_id = get_repository().add(
            business_id,
            campaign.model_dump(),
        )
        return jsonify({
            "message": "Campaign created successfully.",
            "campaign_id": campaign_id,
        }), 201
    except Exception:
        return jsonify({"error": "Unable to save campaign."}), 500


@campaigns_bp.route("/<campaign_id>", methods=["GET"])
def get_campaign(campaign_id):
    """Get one campaign belonging to the current business."""
    try:
        business_id = get_current_business_id()
        campaign = get_repository().get_by_id(business_id, campaign_id)

        if campaign is None:
            return jsonify({"error": "Campaign not found."}), 404

        return jsonify({"campaign": campaign}), 200
    except Exception:
        return jsonify({"error": "Unable to load campaign."}), 500


@campaigns_bp.route("/<campaign_id>", methods=["DELETE"])
def delete_campaign(campaign_id):
    """Delete one campaign belonging to the current business."""
    if not validate_csrf_token():
        return jsonify({"error": "Invalid or missing CSRF token."}), 403

    try:
        business_id = get_current_business_id()
        deleted = get_repository().delete(business_id, campaign_id)

        if not deleted:
            return jsonify({"error": "Campaign not found."}), 404

        return jsonify({"message": "Campaign deleted successfully."}), 200
    except Exception:
        return jsonify({"error": "Unable to delete campaign."}), 500
