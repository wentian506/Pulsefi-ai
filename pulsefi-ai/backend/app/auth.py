"""
Firebase Authentication integration (Postgres-backed).

Verifies the Firebase ID token sent by the Next.js frontend in the
`Authorization: Bearer <idToken>` header, and resolves (or creates) the
corresponding Postgres user row so every request has a trusted
`current_user` dict. Firebase is used for identity only here -- the actual
application data lives in Postgres via db_repo.py.
"""
from firebase_admin import auth as firebase_auth
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from app import firebase_init  # noqa: F401  (ensures Admin SDK is initialized first)
from app import db_repo

_bearer = HTTPBearer()


def verify_firebase_token(creds: HTTPAuthorizationCredentials = Depends(_bearer)) -> dict:
    """Verifies the bearer token and returns the decoded Firebase claims."""
    try:
        decoded = firebase_auth.verify_id_token(creds.credentials)
        return decoded
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired authentication token.",
        )


def get_current_user(decoded_token: dict = Depends(verify_firebase_token)) -> dict:
    """
    Resolves the Postgres user row for the authenticated Firebase account,
    creating it on first sign-in (just-in-time provisioning).
    Returns a dict with at least {id, firebase_uid, email, name, role}.
    """
    firebase_uid = decoded_token["uid"]
    return db_repo.get_or_create_user(
        firebase_uid=firebase_uid,
        email=decoded_token.get("email", ""),
        name=decoded_token.get("name", decoded_token.get("email", "New User")),
    )
