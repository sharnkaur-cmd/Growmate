
"""Secure, lazy connection to Firebase Firestore."""

import json
import os
from pathlib import Path

import firebase_admin
from firebase_admin import credentials, firestore


def get_firestore_client():
    """Return a Firestore client using server-side credentials.

    Credentials are loaded only when the database is first requested.
    Supports a JSON environment variable or a local credentials file.
    """
    try:
        firebase_app = firebase_admin.get_app()
    except ValueError:
        service_account_json = os.getenv("FIREBASE_SERVICE_ACCOUNT_JSON")
        credentials_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
        project_id = os.getenv("FIREBASE_PROJECT_ID")

        if service_account_json:
            try:
                service_account_info = json.loads(service_account_json)
            except json.JSONDecodeError as exc:
                raise RuntimeError(
                    "FIREBASE_SERVICE_ACCOUNT_JSON is not valid JSON."
                ) from exc

            firebase_credentials = credentials.Certificate(
                service_account_info
            )
            project_id = project_id or service_account_info.get("project_id")

        elif credentials_path:
            credential_file = Path(credentials_path)

            if not credential_file.is_file():
                raise RuntimeError(
                    "The Firebase credentials file could not be found."
                )

            firebase_credentials = credentials.Certificate(
                str(credential_file)
            )
        else:
            raise RuntimeError(
                "Configure Firebase credentials before using Firestore."
            )

        options = {"projectId": project_id} if project_id else None

        firebase_app = firebase_admin.initialize_app(
            firebase_credentials,
            options=options,
        )

    return firestore.client(app=firebase_app)
