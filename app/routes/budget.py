
"""API routes for GrowMate Smart Budget Advisor."""

from flask import Blueprint, jsonify, request
from pydantic import ValidationError

from app.models.budget import BudgetRequest
from app.routes.business_profile import validate_csrf_token
from app.services.budget_advisor import recommend_budget

budget_bp = Blueprint("budget", __name__, url_prefix="/api/budget")


@budget_bp.post("/recommend")
def get_budget_recommendation():
    """Validate budget inputs and return a planning recommendation."""

    if not validate_csrf_token():
        return jsonify({"error": "Invalid or missing CSRF token."}), 403

    if not request.is_json:
        return jsonify({"error": "Request must contain JSON data."}), 400

    try:
        budget_request = BudgetRequest.model_validate(request.get_json())

        result = recommend_budget(
            total_budget=budget_request.total_budget,
            objective=budget_request.objective,
            target_group=budget_request.target_group,
            platforms=budget_request.platforms,
        )

        return jsonify(result), 200

    except ValidationError as error:
        return jsonify({
            "error": "Please check the entered budget details.",
            "details": error.errors(include_url=False),
        }), 400

    except ValueError as error:
        return jsonify({"error": str(error)}), 400
