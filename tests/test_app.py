
from flask import request

from app import create_app


def test_homepage_loads():
    """The homepage should load successfully."""
    client = create_app().test_client()

    response = client.get("/")

    assert response.status_code == 200
    assert b"GrowMate" in response.data


def test_health_endpoint():
    """The health endpoint should return the expected status."""
    client = create_app().test_client()

    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json["status"] == "healthy"
    assert response.json["application"] == "GrowMate"


def test_security_headers():
    """Responses should include important browser security headers."""
    client = create_app().test_client()

    response = client.get("/")

    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "DENY"
    assert response.headers["Referrer-Policy"] == "no-referrer"
    assert "default-src 'self'" in response.headers["Content-Security-Policy"]


def test_not_found_response():
    """Unknown routes should return a consistent JSON error."""
    client = create_app().test_client()

    response = client.get("/this-page-does-not-exist")

    assert response.status_code == 404
    assert response.json == {"error": "Resource not found."}
def test_large_request_is_rejected():
    """Requests larger than 1 MB should receive HTTP 413."""
    app = create_app()

    def receive_upload():
        request.get_data()
        return "", 200

    app.add_url_rule(
        "/test-upload",
        view_func=receive_upload,
        methods=["POST"],
    )

    client = app.test_client()

    response = client.post(
        "/test-upload",
        data=b"x" * (1024 * 1024 + 1),
        content_type="application/octet-stream",
    )

    assert response.status_code == 413
    assert response.json == {
        "error": "Request is too large. Maximum size is 1 MB."
    }