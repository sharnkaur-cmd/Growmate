
import os

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template
from werkzeug.exceptions import RequestEntityTooLarge

from app.routes.business_profile import business_profile_bp
from app.routes.content_studio import content_studio_bp
from app.routes.products import products_bp
from app.routes.customers import customers_bp
from app.routes.campaigns import campaigns_bp
from app.routes.offers import offers_bp
from app.routes.budget import budget_bp
from app.routes.campaign_analytics import campaign_analytics_bp
from app.routes.advisor_chat import advisor_chat_bp
from app.routes.experiments import experiments_bp
from app.routes.business_model import business_model_bp


def create_app():
    """Create and configure the GrowMate application."""
    load_dotenv()

    app = Flask(
        __name__,
        template_folder="../templates",
        static_folder="../static",
    )

    # Load application settings.
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")

    if not app.config["SECRET_KEY"]:
        raise RuntimeError("SECRET_KEY must be configured.")

    app.config["DEBUG"] = os.getenv(
        "FLASK_DEBUG", "false"
    ).lower() == "true"

    app.config["MAX_CONTENT_LENGTH"] = 1 * 1024 * 1024

    # Configure session cookie protection.
    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
    app.config["SESSION_COOKIE_SECURE"] = not app.config["DEBUG"]

    # Register application API routes.
    app.register_blueprint(business_profile_bp)
    app.register_blueprint(content_studio_bp)
    app.register_blueprint(products_bp)
    app.register_blueprint(customers_bp)
    app.register_blueprint(campaigns_bp)
    app.register_blueprint(offers_bp)
    app.register_blueprint(budget_bp)
    app.register_blueprint(campaign_analytics_bp)
    app.register_blueprint(advisor_chat_bp)
    app.register_blueprint(experiments_bp)
    app.register_blueprint(business_model_bp)

    @app.after_request
    def add_security_headers(response):
        """Attach security headers to every response."""
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; "
            "script-src 'self'; "
            "style-src 'self'; "
            "img-src 'self' data:; "
            "connect-src 'self'; "
            "frame-ancestors 'none'; "
            "base-uri 'self'; "
            "form-action 'self'"
        )
        return response

    @app.errorhandler(RequestEntityTooLarge)
    def handle_large_request(error):
        """Return a safe response when a request exceeds the size limit."""
        return jsonify({
            "error": "Request is too large. Maximum size is 1 MB."
        }), 413

    @app.errorhandler(404)
    def handle_not_found(error):
        """Return a consistent response for unknown routes."""
        return jsonify({"error": "Resource not found."}), 404

    # Homepage.
    @app.get("/")
    def home():
        """Render the GrowMate homepage."""
        return render_template("index.html")

    # Dashboard.
    @app.get("/dashboard")
    def dashboard_page():
        """Render the GrowMate business overview dashboard."""
        return render_template("dashboard.html")

    # Business Profile.
    @app.get("/business-profile")
    def business_profile_page():
        """Render the business profile form."""
        return render_template("business_profile.html")

    # Content Studio.
    @app.get("/content-studio")
    def content_studio_page():
        """Render the Content Studio interface."""
        return render_template("content_studio.html")

    # Products and Services.
    @app.get("/products")
    def products_page():
        """Render the products and services management page."""
        return render_template("products.html")

    # Customers.
    @app.get("/customers")
    def customers_page():
        """Render the customer management page."""
        return render_template("customers.html")

    # Campaigns.
    @app.get("/campaigns")
    def campaigns_page():
        return render_template("campaigns.html")

    # Offers.
    @app.get("/offers")
    def offers_page():
        return render_template("offers.html")

    # Budget.
    @app.get("/budget")
    def budget_page():
        return render_template("budget.html")

    # Analytics.
    @app.get("/analytics")
    def analytics_page():
        return render_template("analytics.html")

    # Campaign Results.
    @app.get("/campaign-results")
    def campaign_results_page():
        return render_template("campaign_results.html")

    # Improvement Coach.
    @app.get("/improvement-coach")
    def improvement_coach_page():
        return render_template("improvement_coach.html")

    # Advisor Chat.
    @app.get("/advisor-chat")
    def advisor_chat_page():
        return render_template("advisor_chat.html")

    # Campaign Experiment Lab.
    @app.get("/experiments")
    def experiments_page():
        """Render the Campaign Experiment Lab."""
        return render_template("experiments.html")

    # Business Growth.
    @app.get("/business-model")
    def business_model_page():
        """Render the Business Model growth planner."""
        return render_template("business_model.html")

    # Pricing Plan Details.
    @app.get("/plans/<plan_type>")
    def plan_details_page(plan_type):
        """Display complete details for the selected pricing plan."""

        plans = {
            "starter": {
                "name": "Starter",
                "duration": "7 DAYS",
                "price": "₹499",
                "description": (
                    "Get started with GrowMate and explore "
                    "smarter marketing for 7 days."
                ),
                "features": [
                    "Business profile setup",
                    "Products and services management",
                    "AI-powered marketing content creation",
                    "Marketing campaign planning",
                    "Customer management",
                    "Basic marketing analytics",
                    "7 days of plan access",
                ],
            },

            "growth": {
                "name": "Growth",
                "duration": "15 DAYS",
                "price": "₹999",
                "description": (
                    "Grow your business with a 15-day "
                    "marketing plan."
                ),
                "features": [
                    "Everything included in Starter",
                    "Create and manage marketing campaigns",
                    "Manage promotional offers",
                    "Marketing budget planning",
                    "Campaign performance tracking",
                    "Business growth planning",
                    "15 days of plan access",
                ],
            },

            "business": {
                "name": "Business",
                "duration": "30 DAYS",
                "price": "₹1,499",
                "description": (
                    "Build a consistent marketing workflow "
                    "with a 30-day plan."
                ),
                "features": [
                    "Everything included in Growth",
                    "Advanced campaign analytics",
                    "Campaign Experiment Lab",
                    "Marketing improvement recommendations",
                    "Business growth planning",
                    "Track campaign results",
                    "30 days of plan access",
                ],
            },
        }

        plan = plans.get(plan_type.lower())

        if plan is None:
            return jsonify({
                "error": "Pricing plan not found."
            }), 404

        return render_template(
            "plan_details.html",
            plan=plan,
        )

    # Application Health.
    @app.get("/api/health")
    def health():
        """Return basic application health information."""
        return jsonify({
            "status": "healthy",
            "application": "GrowMate",
            "message": "Marketing that grows with you",
        })

    return app
