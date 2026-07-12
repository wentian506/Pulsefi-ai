"""Business profile creation/lookup — every other route hangs off a business_id."""
from fastapi import APIRouter, Depends

from app.auth import get_current_user
from app import db_repo
from app.models.schemas import BusinessCreate, BusinessOut
from app.ml.feature_builder import DEFAULT_FEATURES

router = APIRouter(prefix="/api/business", tags=["business"])


@router.post("", response_model=BusinessOut)
def create_business(payload: BusinessCreate, user: dict = Depends(get_current_user)):
    biz = db_repo.create_business(
        user_id=user["id"], name=payload.name, gstin=payload.gstin,
        sector=payload.sector, location=payload.location, latest_features=DEFAULT_FEATURES,
    )
    return biz


@router.get("", response_model=list[BusinessOut])
def list_my_businesses(user: dict = Depends(get_current_user)):
    return db_repo.list_businesses_for_user(user["id"])


def get_owned_business(business_id: str, user: dict) -> dict:
    return db_repo.get_owned_business_or_404(business_id, user["id"])
