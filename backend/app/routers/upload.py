"""Document upload -> OCR -> feature-vector update pipeline."""
from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException

from app.auth import get_current_user
from app import db_repo
from app.models.schemas import DocumentOut
from app.ml.feature_builder import ensure_complete, apply_document_signal
from app.ocr.ocr_service import process_document
from app.utils.storage import upload_document_bytes
from app.routers.business import get_owned_business

router = APIRouter(prefix="/api/documents", tags=["documents"])

ALLOWED_TYPES = {
    "gst_pdf", "invoice_pdf", "invoice_image", "upi_screenshot",
    "bank_statement", "aa_data", "epfo_statement",
}


@router.post("/{business_id}", response_model=DocumentOut)
async def upload_document(
    business_id: str,
    doc_type: str = Form(...),
    file: UploadFile = File(...),
    user: dict = Depends(get_current_user),
):
    if doc_type not in ALLOWED_TYPES:
        raise HTTPException(status_code=400, detail=f"doc_type must be one of {sorted(ALLOWED_TYPES)}")

    biz = get_owned_business(business_id, user)
    file_bytes = await file.read()

    doc = db_repo.add_document(biz["id"], doc_type, file.filename)

    try:
        # Store the original file in Firebase Storage first, so the record
        # links back to it even if OCR extraction is imperfect or fails.
        storage_url = upload_document_bytes(
            biz["id"], file.filename, file_bytes,
            content_type=file.content_type or "application/octet-stream",
        )
        db_repo.update_document(biz["id"], doc["id"], storage_url=storage_url)
        doc["storage_url"] = storage_url

        ocr_data = process_document(file_bytes, doc_type)
        db_repo.update_document(biz["id"], doc["id"], ocr_data=ocr_data, status="processed")
        doc["ocr_data"] = ocr_data
        doc["status"] = "processed"

        current_features = ensure_complete(biz.get("latest_features") or {})
        updated_features = apply_document_signal(current_features, doc_type, ocr_data)
        db_repo.update_business_features(biz["id"], updated_features)

    except Exception as exc:
        db_repo.update_document(biz["id"], doc["id"], status="failed")
        raise HTTPException(status_code=422, detail=f"Document processing failed: {exc}")

    return doc


@router.get("/{business_id}", response_model=list[DocumentOut])
def list_documents(business_id: str, user: dict = Depends(get_current_user)):
    biz = get_owned_business(business_id, user)
    return db_repo.list_documents(biz["id"])
