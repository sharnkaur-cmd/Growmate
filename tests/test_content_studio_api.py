
"""Tests for the Content Studio API without external service calls."""

from types import SimpleNamespace
from unittest.mock import patch

import pytest

from app import create_app


@pytest.fixture
def client():
    app = create_app()
    app.config.update(
        TESTING=True,
        SECRET_KEY="test-secret-key",
        SESSION_COOKIE_SECURE=False,
    )

    with app.test_client() as test_client:
        yield test_client


def get_csrf_token(client):
    response = client.get("/api/csrf-token")
    assert response.status_code == 200
    return response.get_json()["csrf_token"]


def test_generate_content_requires_csrf(client):
    response = client.post(
        "/api/content/generate",
        json={
            "product_name": "Fresh Coffee",
            "platform": "Instagram",
            "language": "English",
        },
    )

    assert response.status_code == 403


def test_generate_content_requires_json(client):
    token = get_csrf_token(client)

    response = client.post(
        "/api/content/generate",
        data="not-json",
        headers={"X-CSRF-Token": token},
    )

    assert response.status_code == 415


def test_generate_content_rejects_invalid_request(client):
    token = get_csrf_token(client)

    response = client.post(
        "/api/content/generate",
        json={
            "product_name": "A",
            "platform": "Instagram",
            "language": "English",
        },
        headers={"X-CSRF-Token": token},
    )

    assert response.status_code == 400


@patch("app.routes.content_studio.BusinessProfileRepository")
@patch("app.routes.content_studio.get_firestore_client")
def test_generate_content_requires_business_profile(
    mock_firestore,
    mock_repository,
    client,
):
    token = get_csrf_token(client)
    mock_repository.return_value.get.return_value = None

    response = client.post(
        "/api/content/generate",
        json={
            "product_name": "Fresh Coffee",
            "product_description": "Freshly brewed coffee",
            "platform": "Instagram",
            "language": "English",
        },
        headers={"X-CSRF-Token": token},
    )

    assert response.status_code == 404
    assert "business profile" in response.get_json()["error"].lower()


@patch("app.routes.content_studio.generate_marketing_content")
@patch("app.routes.content_studio.BusinessProfileRepository")
@patch("app.routes.content_studio.get_firestore_client")
def test_generate_content_success(
    mock_firestore,
    mock_repository,
    mock_generate,
    client,
):
    token = get_csrf_token(client)

    mock_repository.return_value.get.return_value = SimpleNamespace(
        business_name="Test Cafe",
        business_type="Cafe",
        target_audience="Local coffee lovers",
    )

    mock_generate.return_value = {
        "caption": "Enjoy freshly brewed coffee!",
        "call_to_action": "Visit us today",
        "hashtags": ["#Coffee", "#Cafe"],
    }

    response = client.post(
        "/api/content/generate",
        json={
            "product_name": "Fresh Coffee",
            "product_description": "Freshly brewed coffee",
            "platform": "Instagram",
            "language": "English",
        },
        headers={"X-CSRF-Token": token},
    )

    assert response.status_code == 200
    assert response.get_json()["content"]["caption"] == (
        "Enjoy freshly brewed coffee!"
    )
    mock_generate.assert_called_once()
