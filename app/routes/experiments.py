
"""API routes for Campaign Experiment Lab."""

from flask import Blueprint, current_app, jsonify, request
from pydantic import ValidationError

from app.models.experiment import Experiment
from app.models.experiment_result import ExperimentResult
from app.repositories.campaign_repository import CampaignRepository
from app.repositories.experiment_repository import ExperimentRepository
from app.repositories.experiment_result_repository import (
    ExperimentResultRepository,
)
from app.routes.business_profile import (
    get_current_business_id,
    validate_csrf_token,
)
from app.services.experiment_service import compare_variants
from app.services.firestore import get_firestore_client


experiments_bp = Blueprint(
    "experiments",
    __name__,
    url_prefix="/api/experiments",
)


def get_repository():
    """Create the experiment repository."""
    return ExperimentRepository()


def get_result_repository():
    """Create the experiment result repository."""
    return ExperimentResultRepository()


def get_campaign_repository():
    """Create the campaign repository."""
    return CampaignRepository(get_firestore_client())


def check_csrf():
    """Validate CSRF protection for write requests."""
    return validate_csrf_token()


def validate_campaign_ownership(business_id, campaign_id):
    """Check that a campaign belongs to the current business."""
    campaign = get_campaign_repository().get_by_id(
        business_id,
        campaign_id,
    )
    return campaign is not None


def get_owned_experiment(repository, business_id, experiment_id):
    """Retrieve an experiment belonging to the current business."""
    existing = repository.get_by_id(business_id, experiment_id)

    if existing is None:
        return None

    experiment_data = {
        key: value
        for key, value in existing.items()
        if key not in {"id", "business_id"}
    }

    return Experiment.model_validate(experiment_data)


@experiments_bp.route("", methods=["GET", "POST"])
def experiments():
    """List experiments or create a new experiment."""

    business_id = get_current_business_id()
    repository = get_repository()

    if request.method == "GET":
        try:
            return jsonify({
                "experiments": repository.get_all(business_id)
            }), 200
        except Exception:
            current_app.logger.exception("Unable to retrieve experiments")
            return jsonify({
                "error": "Unable to retrieve experiments."
            }), 500

    if not check_csrf():
        return jsonify({"error": "Invalid security token."}), 403

    try:
        payload = request.get_json(silent=True)

        if not isinstance(payload, dict):
            return jsonify({
                "error": "A valid JSON object is required."
            }), 400

        experiment = Experiment.model_validate(payload)

        if not validate_campaign_ownership(
            business_id,
            experiment.campaign_id,
        ):
            return jsonify({
                "error": "Selected campaign was not found in your business."
            }), 404

        saved = repository.add(business_id, experiment)

        return jsonify({
            "message": "Experiment created successfully.",
            "experiment": saved,
        }), 201

    except ValidationError as error:
        return jsonify({
            "error": "Please check the experiment details.",
            "details": error.errors(include_context=False),
        }), 400
    except Exception:
        current_app.logger.exception("Unable to create experiment")
        return jsonify({
            "error": "Unable to create experiment."
        }), 500


@experiments_bp.route("/<experiment_id>", methods=["GET", "PUT", "DELETE"])
def experiment_detail(experiment_id):
    """Retrieve, update or delete a business-owned experiment."""

    business_id = get_current_business_id()
    repository = get_repository()

    try:
        existing = repository.get_by_id(business_id, experiment_id)

        if existing is None:
            return jsonify({"error": "Experiment not found."}), 404

        if request.method == "GET":
            return jsonify({"experiment": existing}), 200

        if not check_csrf():
            return jsonify({"error": "Invalid security token."}), 403

        if request.method == "DELETE":
            if repository.delete(business_id, experiment_id):
                get_result_repository().delete_by_experiment(
                    experiment_id,
                    business_id,
                )

                return jsonify({
                    "message": (
                        "Experiment and its recorded results deleted."
                    )
                }), 200

            return jsonify({
                "error": "Experiment could not be deleted."
            }), 404

        payload = request.get_json(silent=True)

        if not isinstance(payload, dict):
            return jsonify({
                "error": "A valid JSON object is required."
            }), 400

        experiment = Experiment.model_validate(payload)

        if not validate_campaign_ownership(
            business_id,
            experiment.campaign_id,
        ):
            return jsonify({
                "error": "Selected campaign was not found in your business."
            }), 404

        updated = repository.update(
            business_id,
            experiment_id,
            experiment,
        )

        if updated is None:
            return jsonify({"error": "Experiment not found."}), 404

        return jsonify({
            "message": "Experiment updated successfully.",
            "experiment": updated,
        }), 200

    except ValidationError as error:
        return jsonify({
            "error": "Please check the experiment details.",
            "details": error.errors(include_context=False),
        }), 400
    except Exception:
        current_app.logger.exception(
            "Unable to process experiment request"
        )
        return jsonify({
            "error": "Unable to process experiment request."
        }), 500


@experiments_bp.route("/<experiment_id>/results", methods=["GET", "POST"])
def experiment_results(experiment_id):
    """Retrieve or record actual results for experiment variations."""

    business_id = get_current_business_id()
    experiment_repository = get_repository()
    result_repository = get_result_repository()

    try:
        existing = experiment_repository.get_by_id(
            business_id,
            experiment_id,
        )

        if existing is None:
            return jsonify({"error": "Experiment not found."}), 404

        if request.method == "GET":
            results = result_repository.get_by_experiment(
                experiment_id,
                business_id,
            )

            return jsonify({"results": results}), 200

        if not check_csrf():
            return jsonify({"error": "Invalid security token."}), 403

        payload = request.get_json(silent=True)

        if not isinstance(payload, dict):
            return jsonify({
                "error": "A valid JSON object is required."
            }), 400

        result_payload = {
            **payload,
            "experiment_id": experiment_id,
        }

        result = ExperimentResult.model_validate(result_payload)

        saved = result_repository.save(
            experiment_id,
            business_id,
            result,
        )

        return jsonify({
            "message": (
                f"Variation {result.variant} results saved successfully."
            ),
            "result": saved,
        }), 200

    except ValidationError as error:
        return jsonify({
            "error": "Please check the recorded result values.",
            "details": error.errors(include_context=False),
        }), 400
    except ValueError as error:
        return jsonify({"error": str(error)}), 400
    except Exception:
        current_app.logger.exception(
            "Unable to retrieve or save experiment results"
        )
        return jsonify({
            "error": "Unable to process experiment results."
        }), 500


@experiments_bp.route("/<experiment_id>/compare", methods=["POST"])
def compare_experiment(experiment_id):
    """Compare variations using results saved in Firestore."""

    if not check_csrf():
        return jsonify({"error": "Invalid security token."}), 403

    business_id = get_current_business_id()
    experiment_repository = get_repository()
    result_repository = get_result_repository()

    try:
        experiment = get_owned_experiment(
            experiment_repository,
            business_id,
            experiment_id,
        )

        if experiment is None:
            return jsonify({"error": "Experiment not found."}), 404

        saved_results = result_repository.get_by_experiment(
            experiment_id,
            business_id,
        )

        results_by_variant = {
            result["variant"]: result
            for result in saved_results
        }

        comparison = compare_variants(
            experiment,
            results_by_variant.get("A"),
            results_by_variant.get("B"),
        )

        return jsonify({"comparison": comparison}), 200

    except (ValidationError, ValueError) as error:
        return jsonify({"error": str(error)}), 400
    except Exception:
        current_app.logger.exception("Unable to compare experiment")
        return jsonify({
            "error": "Unable to compare experiment."
        }), 500
