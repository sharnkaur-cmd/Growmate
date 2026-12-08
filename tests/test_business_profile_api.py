
"""Tests for the Business Profile API without a real database."""

from unittest.mock import MagicMock

import app.routes.business_profile as business_profile_routes
from app import create_app


def configure_mock_repository(monkeypatch, repository):
    """Replace Firestore access with a mock for isolated API tests."""
    monkeypatch.setattr(
        business_profile_routes,
        "get_firestore_client",
        lambda: object(),
    )
    monkeypatch.setattr(
        business_profile_routes,
        "BusinessProfileRepository",
        lambda client: repository,
    )


def get_csrf_headers(client):
    """Obtain the CSRF token for the current test session."""
    response = client.get("/api/csrf-token")
    assert response.status_code == 200

    return {"X-CSRF-Token": response.json["csrf_token"]}


def test_get_missing_business_profile(monkeypatch):
    """A new business session should receive a not-found response."""
    repository = MagicMock()
    repository.get.return_value = None
    configure_mock_repository(monkeypatch, repository)

    client = create_app().test_client()
    response = client.get("/api/business-profile")

    assert response.status_code == 404
    assert response.json == {
        "message": "No business profile has been created yet."
    }


def test_create_business_profile(monkeypatch):
    """A valid owner-submitted profile should be saved."""
    repository = MagicMock()
    configure_mock_repository(monkeypatch, repository)

    client = create_app().test_client()
    headers = get_csrf_headers(client)

    response = client.post(
        "/api/business-profile",
        json={
            "business_name": "Owner's Business",
            "business_type": "Retail Shop",
            "city": "Bidar",
            "target_audience": "Local shoppers",
        },
        headers=headers,
    )

    assert response.status_code == 201
    assert response.json["profile"]["business_name"] == "Owner's Business"
    repository.save.assert_called_once()


def test_invalid_business_profile_is_rejected(monkeypatch):
    """Incomplete profile details should not be saved."""
    repository = MagicMock()
    configure_mock_repository(monkeypatch, repository)

    client = create_app().test_client()
    headers = get_csrf_headers(client)

    response = client.post(
        "/api/business-profile",
        json={
            "business_name": "",
            "business_type": "Retail Shop",
            "city": "Bidar",
            "target_audience": "Local shoppers",
        },
        headers=headers,
    )

    assert response.status_code == 400
    repository.save.assert_not_called()


def test_non_json_profile_request_is_rejected(monkeypatch):
    """Profile submissions must use JSON."""
    repository = MagicMock()
    configure_mock_repository(monkeypatch, repository)

    client = create_app().test_client()
    headers = get_csrf_headers(client)

    response = client.post(
        "/api/business-profile",
        data="business profile",
        content_type="text/plain",
        headers=headers,
    )

    assert response.status_code == 415
    repository.save.assert_not_called()


def test_profile_submission_without_csrf_token_is_rejected(monkeypatch):
    """POST requests without a CSRF token must be rejected."""
    repository = MagicMock()
    configure_mock_repository(monkeypatch, repository)

    client = create_app().test_client()

    response = client.post(
        "/api/business-profile",
        json={
            "business_name": "Owner's Business",
            "business_type": "Retail Shop",
            "city": "Bidar",
            "target_audience": "Local shoppers",
        },
    )

    assert response.status_code == 403
    repository.save.assert_not_called()
