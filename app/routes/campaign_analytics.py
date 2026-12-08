
"""API routes for GrowMate campaign analytics and actual results."""

from flask import Blueprint, current_app, jsonify, request
from pydantic import ValidationError
from app.repositories.experiment_repository import ExperimentRepository
from app.repositories.experiment_result_repository import (
    ExperimentResultRepository,
)

from app.models.campaign_result import CampaignResult
from app.repositories.campaign_repository import CampaignRepository
from app.repositories.campaign_result_repository import (
    CampaignResultRepository,
)
from app.routes.business_profile import (
    get_current_business_id,
    validate_csrf_token,
)
from app.services.campaign_analytics import calculate_campaign_analytics
from app.services.firestore import get_firestore_client
from app.models.improvement import ImprovementRequest
from app.services.improvement_coach import build_improvement_prompt
from app.services.content_studio import generate_ai_response

campaign_analytics_bp = Blueprint(
    "campaign_analytics",
    __name__,
    url_prefix="/api/analytics",
)



@campaign_analytics_bp.get("/campaigns")
def get_campaign_analytics():
    """Return saved campaigns together with their actual performance."""

    try:
        business_id = get_current_business_id()
        db = get_firestore_client()

        campaign_repository = CampaignRepository(db)
        result_repository = CampaignResultRepository(db)

        saved_campaigns = campaign_repository.get_all(business_id)
        saved_results = result_repository.get_all(business_id)

        results_by_campaign = {
            result["campaign_id"]: result
            for result in saved_results
        }

        combined_campaigns = []

        for campaign in saved_campaigns:
            campaign_id = campaign["id"]
            actual_result = results_by_campaign.get(campaign_id)

            combined_campaigns.append({
                "id": campaign_id,
                "campaign_name": campaign.get("campaign_name"),
                "product_id": campaign.get("product_id"),
                "objective": campaign.get("objective"),
                "platform": campaign.get("platform"),
                "target_group": campaign.get("target_group"),
                "budget": campaign.get("budget"),
                "duration_days": campaign.get("duration_days"),
                "results_recorded": actual_result is not None,
                "actual_results": actual_result,
            })

        analytics = calculate_campaign_analytics(saved_results)
        analytics["campaigns"] = combined_campaigns

        return jsonify(analytics), 200

    except RuntimeError:
        return jsonify({
            "error": "Analytics service is temporarily unavailable."
        }), 503

    except Exception:
        return jsonify({
            "error": "Unable to load campaign analytics."
        }), 500



@campaign_analytics_bp.post("/results")
def save_campaign_results():
    """Save actual results for an existing campaign."""

    if not validate_csrf_token():
        return jsonify({"error": "Invalid or missing security token."}), 403

    if not request.is_json:
        return jsonify({"error": "A JSON request is required."}), 400

    try:
        result_data = CampaignResult.model_validate(request.get_json())
    except ValidationError as error:
        return jsonify({
            "error": "Please check the campaign result fields.",
            "details": error.errors(),
        }), 400

    try:
        business_id = get_current_business_id()
        db = get_firestore_client()

        # Confirm that the selected campaign belongs to this business.
        campaign_repository = CampaignRepository(db)
        campaign = campaign_repository.get_by_id(
            business_id,
            result_data.campaign_id,
        )

        if campaign is None:
            return jsonify({
                "error": "Selected campaign was not found. Please select an existing campaign."
            }), 404

        result_repository = CampaignResultRepository(db)

        # Prevent accidentally recording the same campaign twice.
        existing_result = result_repository.get_by_campaign(
            business_id,
            result_data.campaign_id,
        )

        if existing_result is not None:
            return jsonify({
                "error": "Results have already been recorded for this campaign."
            }), 409

        result_to_save = result_data.model_dump()
        result_to_save["campaign_name"] = campaign.get(
        "campaign_name",
        "Campaign",
         )

        result_id = result_repository.add(
        business_id,
        result_to_save,
        )

        return jsonify({
            "message": "Campaign results saved successfully.",
            "result_id": result_id,
        }), 201

    except RuntimeError:
        return jsonify({
            "error": "Campaign results service is temporarily unavailable."
        }), 503

    except Exception:
        return jsonify({
            "error": "Unable to save campaign results."
        }), 500


@campaign_analytics_bp.post("/improvement")
def get_campaign_improvements():
    if not validate_csrf_token():
        return jsonify({"error": "Invalid security token."}), 403

    if not request.is_json:
        return jsonify({"error": "JSON request required."}), 400

    try:
        improvement_request = ImprovementRequest.model_validate(
            request.get_json()
        )
    except ValidationError as error:
        return jsonify({"error": "Invalid campaign selection."}), 400

    try:
        business_id = get_current_business_id()
        db = get_firestore_client()

        campaign_repository = CampaignRepository(db)
        result_repository = CampaignResultRepository(db)

        campaign = campaign_repository.get_by_id(
            business_id,
            improvement_request.campaign_id,
        )

        if campaign is None:
            return jsonify({"error": "Campaign not found."}), 404

        result = result_repository.get_by_campaign(
            business_id,
            improvement_request.campaign_id,
        )

        if result is None:
            return jsonify({
                "error": "Record actual campaign results before requesting AI improvements."
            }), 404

        prompt = build_improvement_prompt(campaign, result)
        recommendations = generate_ai_response(prompt)

        return jsonify({
            "campaign_id": improvement_request.campaign_id,
            "recommendations": recommendations,
        }), 200

    except RuntimeError as error:
        return jsonify({"error": str(error)}), 503

    except Exception:
        return jsonify({
            "error": "Could not generate campaign improvements."
        }), 500
    
@campaign_analytics_bp.get("/experiments")
def get_experiment_analytics():
    """Return A/B experiment performance for the current business."""

    try:
        business_id = get_current_business_id()

        experiment_repository = ExperimentRepository()
        result_repository = ExperimentResultRepository()

        experiments = experiment_repository.get_all(business_id)

        analytics_results = []

        for experiment in experiments:
            experiment_id = experiment.get("id")

            if not experiment_id:
                continue

            saved_results = result_repository.get_by_experiment(
                experiment_id,
                business_id,
            )

            results_by_variant = {
                result["variant"]: result
                for result in saved_results
            }

            variant_a = results_by_variant.get("A")
            variant_b = results_by_variant.get("B")

            success_metric = experiment.get("success_metric")

            def calculate_metrics(result):
                if not result:
                    return None

                clicks = int(result.get("clicks", 0) or 0)
                conversions = int(result.get("conversions", 0) or 0)
                revenue = float(result.get("revenue", 0) or 0)
                engagement = int(result.get("engagement", 0) or 0)

                conversion_rate = (
                    conversions / clicks * 100
                    if clicks > 0
                    else 0
                )

                return {
                    "clicks": clicks,
                    "conversions": conversions,
                    "revenue": revenue,
                    "engagement": engagement,
                    "conversion_rate": round(conversion_rate, 2),
                }

            metrics_a = calculate_metrics(variant_a)
            metrics_b = calculate_metrics(variant_b)

            winner = "Insufficient data"

            if metrics_a and metrics_b:
                value_a = metrics_a[success_metric.lower()]
                value_b = metrics_b[success_metric.lower()]

                if value_a > value_b:
                    winner = "A"
                elif value_b > value_a:
                    winner = "B"
                else:
                    winner = "Tie"

            analytics_results.append({
                "experiment_id": experiment_id,
                "experiment_name": experiment.get("experiment_name"),
                "campaign_id": experiment.get("campaign_id"),
                "success_metric": success_metric,
                "variable_to_test": experiment.get("variable_to_test"),
                "variant_a": metrics_a,
                "variant_b": metrics_b,
                "winner": winner,
                "results_recorded": bool(metrics_a and metrics_b),
            })

        return jsonify({
            "total_experiments": len(experiments),
            "completed_experiments": sum(
                1 for item in analytics_results
                if item["results_recorded"]
            ),
            "experiments": analytics_results,
        }), 200

    except RuntimeError:
        return jsonify({
            "error": "Experiment analytics service is temporarily unavailable."
        }), 503

    except Exception:
        current_app.logger.exception(
            "Unable to load experiment analytics"
        )

        return jsonify({
            "error": "Unable to load experiment analytics."
        }), 500

