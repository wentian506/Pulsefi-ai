"""
Supabase Authentication integration (Postgres-backed).

Verifies the Supabase JWT sent by the Next.js frontend in the
`Authorization: Bearer <access_token>` header, and resolves (or creates)
the corresponding Postgres user row so every request has a trusted
`current_user` dict. Supabase Auth is used for identity only here --
the actual application data lives in Postgres via db_repo.py.
"""
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from app.config import settings
from app import db_repo

_bearer = HTTPBearer()


def verify_supabase_token(creds: HTTPAuthorizationCredentials = Depends(_bearer)) -> dict:
    """Verifies the Supabase JWT bearer token and returns the decoded claims."""
    try:
        decoded = jwt.decode(
            creds.credentials,
            settings.SUPABASE_JWT_SECRET,
            algorithms=["HS256"],
            options={"verify_aud": False},  # Supabase uses 'authenticated' audience
        )
        return decoded
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication token has expired.",
        )
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired authentication token.",
        )


def get_current_user(decoded_token: dict = Depends(verify_supabase_token)) -> dict:
    """
    Resolves the Postgres user row for the authenticated Supabase account,
    creating it on first sign-in (just-in-time provisioning).
    Returns a dict with at least {id, supabase_uid, email, name, role}.
    """
    supabase_uid = decoded_token["sub"]  # Supabase user UUID is in the 'sub' claim
    email = decoded_token.get("email", "")
    # Supabase stores full name in user_metadata
    user_metadata = decoded_token.get("user_metadata", {})
    name = (
        user_metadata.get("full_name")
        or user_metadata.get("name")
        or email
        or "New User"
    )
    return db_repo.get_or_create_user(
        supabase_uid=supabase_uid,
        email=email,
        name=name,
    )
