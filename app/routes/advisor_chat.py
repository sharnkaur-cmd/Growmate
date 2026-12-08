
"""API routes for the GrowMate AI Advisor Chatbot."""

import logging

from flask import Blueprint, current_app, jsonify, request
from pydantic import ValidationError

from app.models.advisor_chat import AdvisorChatRequest
from app.repositories.business_profile_repository import BusinessProfileRepository
from app.repositories.campaign_repository import CampaignRepository
from app.repositories.product_repository import ProductRepository
from app.routes.business_profile import get_current_business_id, validate_csrf_token
from app.services.advisor_chat import get_advisor_response
from app.services.firestore import get_firestore_client

advisor_chat_bp = Blueprint("advisor_chat", __name__, url_prefix="/api/advisor")
logger = logging.getLogger(__name__)


@advisor_chat_bp.post("/chat")
def chat_with_advisor():
    try:
        if not validate_csrf_token():
            return jsonify({"error": "Invalid security token."}), 403

        if not request.is_json:
            return jsonify({"error": "JSON request required."}), 400

        try:
            chat_request = AdvisorChatRequest.model_validate(request.get_json())
        except ValidationError:
            return jsonify({"error": "Please enter a valid message."}), 400

        business_id = get_current_business_id()
        db = get_firestore_client()

        profile_repository = BusinessProfileRepository(db)
        product_repository = ProductRepository(db)
        campaign_repository = CampaignRepository(db)

        business_profile = profile_repository.get(business_id)

        if not business_profile:
            return jsonify({
                "error": "Please complete your Business Profile first."
            }), 400

        products = product_repository.get_all(business_id)
        campaigns = campaign_repository.get_all(business_id)

        answer = get_advisor_response(
            message=chat_request.message,
            business_profile=business_profile,
            products=products,
            campaigns=campaigns,
        )

        return jsonify({"answer": answer}), 200

    except RuntimeError as error:
        current_app.logger.exception("Advisor runtime error")
        return jsonify({"error": str(error)}), 503

    except Exception:
        current_app.logger.exception("Unexpected AI Advisor Chatbot error")
        return jsonify({
            "error": "Could not generate an advisor response."
        }), 500
