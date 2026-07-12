"""
Supabase Storage helper — uploads raw document bytes and returns a public
URL to store on the Document record.

Replaces the Firebase Storage implementation. Uses the Supabase admin
client initialized in supabase_client.py — no separate credentials needed
beyond SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY.
"""
import uuid
from app.config import settings
from app.supabase_client import get_supabase


def upload_document_bytes(
    business_id: str,
    filename: str,
    file_bytes: bytes,
    content_type: str = "application/octet-stream",
) -> str:
    """
    Stores the file under documents/{business_id}/{uuid}_{filename} in the
    Supabase Storage bucket and returns a public URL.

    Uses a random prefix (not the original filename alone) to avoid
    collisions when the same filename is uploaded twice for one business.
    """
    supabase = get_supabase()
    bucket = settings.SUPABASE_STORAGE_BUCKET
    blob_path = f"{business_id}/{uuid.uuid4().hex}_{filename}"

    supabase.storage.from_(bucket).upload(
        path=blob_path,
        file=file_bytes,
        file_options={"content-type": content_type, "upsert": "false"},
    )

    # Get the public URL from Supabase Storage
    result = supabase.storage.from_(bucket).get_public_url(blob_path)
    return result
