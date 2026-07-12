"""
Single shared place that initializes the Firebase Admin SDK.

Both auth.py (token verification) and utils/storage.py (file uploads) need
the SDK initialized before they can do anything -- centralizing it here
avoids double-initialization and import-order bugs between the two.
Firebase is used for Auth + Storage only in this build; application data
lives in Postgres (see database.py / db_repo.py).
"""
import json
import firebase_admin
from firebase_admin import credentials

from app.config import settings


def _load_credentials():
    """
    Two supported ways to provide the service account:
      1. FIREBASE_SERVICE_ACCOUNT_JSON -- the full JSON pasted as one env var
         (handy for hosts without file uploads on the free tier, and you
         shouldn't commit the JSON file to git either way).
      2. FIREBASE_SERVICE_ACCOUNT_PATH -- a path to the JSON file on disk
         (convenient for local development).
    """
    if settings.FIREBASE_SERVICE_ACCOUNT_JSON.strip():
        return credentials.Certificate(json.loads(settings.FIREBASE_SERVICE_ACCOUNT_JSON))
    return credentials.Certificate(settings.FIREBASE_SERVICE_ACCOUNT_PATH)


if not firebase_admin._apps:
    try:
        cred = _load_credentials()
        firebase_admin.initialize_app(cred, {"storageBucket": settings.FIREBASE_STORAGE_BUCKET})
    except Exception as exc:  # pragma: no cover - misconfiguration guard
        # Don't crash the whole module at import time so local dev without
        # Firebase creds can still explore non-auth-gated routes / docs.
        print(f"[firebase_init] Firebase Admin SDK not initialized: {exc}")
