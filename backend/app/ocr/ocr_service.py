"""
OCR module — extracts structured fields from GST PDFs, invoices, UPI
screenshots and bank statements.

Two backends are supported, switched by the USE_GOOGLE_VISION env var:
  * Tesseract (default) — fully local, no API key needed. Works out of the
    box on Railway because nixpacks.toml installs the `tesseract` system
    binary during the build. Also the simplest path for local dev.
  * Google Vision API — higher accuracy on noisy phone-camera photos, needs
    a GCP service-account key. Opt in with USE_GOOGLE_VISION=true.

Either way the output is normalised into the same JSON shape so the rest of
the app (routers, DB, frontend) never needs to know which backend ran.
"""
import re
from datetime import datetime
from typing import Optional

from app.config import settings

# ---------------------------------------------------------------------------
# Regex patterns for the fields the spec asks us to extract
# ---------------------------------------------------------------------------
GSTIN_RE = re.compile(r"\b\d{2}[A-Z]{5}\d{4}[A-Z]{1}[A-Z\d]{1}Z[A-Z\d]{1}\b")
INVOICE_NO_RE = re.compile(r"(?:invoice|inv)[\s#:\-]*([A-Z0-9\-\/]{4,20})", re.I)
DATE_RE = re.compile(r"\b(\d{1,2}[\/\-.]\d{1,2}[\/\-.]\d{2,4})\b")
AMOUNT_RE = re.compile(r"(?:total|amount|grand total)[\s:₹Rs.]*([\d,]+\.?\d{0,2})", re.I)
TAX_RE = re.compile(r"(?:gst|tax|cgst|sgst|igst)[\s:₹Rs.]*([\d,]+\.?\d{0,2})", re.I)
PAYMENT_STATUS_RE = re.compile(r"\b(paid|unpaid|pending|overdue|due)\b", re.I)


def _extract_text_tesseract(image_bytes: bytes) -> str:
    """Default backend. Needs the `tesseract` system binary -- installed
    automatically on Railway via nixpacks.toml; install locally with
    `apt install tesseract-ocr` (Linux) or `brew install tesseract` (Mac)."""
    import io
    import pytesseract
    from PIL import Image

    image = Image.open(io.BytesIO(image_bytes))
    return pytesseract.image_to_string(image)


def _extract_text_google_vision(image_bytes: bytes) -> str:  # pragma: no cover
    """
    Uses Google Vision's OCR. Credentials come from one of:
      * GOOGLE_VISION_CREDENTIALS_JSON -- full service-account JSON pasted as
        one env var (handy for hosts without file uploads on the free tier).
      * GOOGLE_APPLICATION_CREDENTIALS -- a path to the JSON file on disk
        (the standard Google Cloud SDK convention, convenient locally).
    """
    import json
    from google.cloud import vision
    from google.oauth2 import service_account

    if settings.GOOGLE_VISION_CREDENTIALS_JSON.strip():
        info = json.loads(settings.GOOGLE_VISION_CREDENTIALS_JSON)
        creds = service_account.Credentials.from_service_account_info(info)
        client = vision.ImageAnnotatorClient(credentials=creds)
    else:
        # Falls back to GOOGLE_APPLICATION_CREDENTIALS on disk, the default
        # Google Cloud SDK behaviour.
        client = vision.ImageAnnotatorClient()

    image = vision.Image(content=image_bytes)
    response = client.text_detection(image=image)
    if response.error.message:
        raise RuntimeError(response.error.message)
    return response.full_text_annotation.text if response.full_text_annotation else ""


def extract_text(file_bytes: bytes) -> str:
    if settings.USE_GOOGLE_VISION:
        return _extract_text_google_vision(file_bytes)
    return _extract_text_tesseract(file_bytes)


def parse_fields(raw_text: str) -> dict:
    """Pulls the structured fields the spec requires out of raw OCR text."""
    gstin_match = GSTIN_RE.search(raw_text)
    invoice_match = INVOICE_NO_RE.search(raw_text)
    date_match = DATE_RE.search(raw_text)
    amount_match = AMOUNT_RE.search(raw_text)
    tax_match = TAX_RE.search(raw_text)
    status_match = PAYMENT_STATUS_RE.search(raw_text)

    def _num(m: Optional[re.Match]) -> Optional[float]:
        if not m:
            return None
        try:
            return float(m.group(1).replace(",", ""))
        except ValueError:
            return None

    amount = _num(amount_match)
    tax = _num(tax_match)

    # crude vendor/customer heuristic: first non-empty line often carries the
    # letterhead vendor name; "Bill To" / "Customer" line carries the customer.
    lines = [l.strip() for l in raw_text.splitlines() if l.strip()]
    vendor = lines[0] if lines else None
    customer = None
    for i, l in enumerate(lines):
        if re.search(r"bill to|customer|buyer", l, re.I) and i + 1 < len(lines):
            customer = lines[i + 1]
            break

    return {
        "gst_number": gstin_match.group(0) if gstin_match else None,
        "invoice_number": invoice_match.group(1) if invoice_match else None,
        "date": date_match.group(1) if date_match else None,
        "vendor": vendor,
        "customer": customer,
        "payment_status": status_match.group(1).lower() if status_match else None,
        "tax": tax,
        "amount": amount,
        "total": (amount or 0) + (tax or 0) if (amount or tax) else None,
        "extracted_at": datetime.utcnow().isoformat(),
        "raw_text_preview": raw_text[:500],
    }


def process_document(file_bytes: bytes, doc_type: str) -> dict:
    """Main entry point used by the /upload route."""
    text = extract_text(file_bytes)
    fields = parse_fields(text)
    fields["doc_type"] = doc_type
    return fields
