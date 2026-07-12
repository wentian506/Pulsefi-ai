"""
Single shared Supabase admin client for PulseFi AI backend.

Replaces firebase_init.py — used by auth.py (JWT verification) and
utils/storage.py (file uploads to Supabase Storage).

Uses the SERVICE_ROLE key so it can bypass Row Level Security and manage
files in any bucket — never expose this key to the frontend.
"""
from supabase import create_client, Client
from app.config import settings

_supabase_client: Client | None = None


def get_supabase() -> Client:
    """Returns a shared Supabase admin client (created once, reused)."""
    global _supabase_client
    if _supabase_client is None:
        _supabase_client = create_client(
            settings.SUPABASE_URL,
            settings.SUPABASE_SERVICE_ROLE_KEY,
        )
    return _supabase_client
