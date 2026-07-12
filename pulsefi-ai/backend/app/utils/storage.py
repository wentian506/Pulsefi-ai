"""
Firebase Storage helper — uploads raw document bytes and returns a public
download URL to store on the Document record.

Uses the same Firebase Admin SDK app initialized in firebase_init.py, so it
needs no separate credentials beyond FIREBASE_STORAGE_BUCKET being set.
"""
import uuid
from app import firebase_init  # noqa: F401  (ensures Admin SDK is initialized first)
from firebase_admin import storage as fb_storage


def upload_document_bytes(business_id: str, filename: str, file_bytes: bytes, content_type: str = "application/octet-stream") -> str:
    """
    Stores the file under documents/{business_id}/{uuid}_{filename} in the
    default Storage bucket and returns a public URL.

    Uses a random prefix (not the original filename alone) to avoid
    collisions when the same filename is uploaded twice for one business.
    """
    bucket = fb_storage.bucket()
    blob_path = f"documents/{business_id}/{uuid.uuid4().hex}_{filename}"
    blob = bucket.blob(blob_path)
    blob.upload_from_string(file_bytes, content_type=content_type)
    # NOTE: make_public() is the simplest option for a hackathon build. For
    # production, prefer blob.generate_signed_url(expiration=...) so files
    # aren't world-readable by anyone with the URL.
    blob.make_public()
    return blob.public_url
