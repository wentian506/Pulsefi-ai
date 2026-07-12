"""AI Financial Coach: rule-based, explainable recommendations derived from
whichever score dimensions are currently weakest."""
from fastapi import APIRouter, Depends

from app.auth import get_current_user
from app import db_repo
from app.models.schemas import CoachItemOut
from app.ml.predict import compute_living_identity, LABELS
from app.ml.feature_builder import ensure_complete
from app.routers.business import get_owned_business

router = APIRouter(prefix="/api/coach", tags=["coach"])

IMPACT_ESTIMATE = {
    "stability": 5, "growth": 4, "cashflow": 6, "digital": 3,
    "compliance": 4, "liquidity": 4, "fraud_risk": 3, "loan_readiness": 5,
}


@router.get("/{business_id}", response_model=list[CoachItemOut])
def get_recommendations(business_id: str, user: dict = Depends(get_current_user)):
    biz = get_owned_business(business_id, user)

    existing = db_repo.get_open_coach_items(biz["id"])
    if existing:
        return existing

    features = ensure_complete(biz.get("latest_features") or {})
    identity = compute_living_identity(features)

    # Recommend against the 4 weakest dimensions (excluding fraud_risk & loan_readiness,
    # which are outcomes rather than levers).
    levers = ["stability", "growth", "cashflow", "digital", "compliance", "liquidity"]
    weakest = sorted(levers, key=lambda k: identity[k]["value"])[:4]

    items = [
        {
            "title": identity[k]["suggestion"].split(".")[0] + ".",
            "why": identity[k]["reason"] + f" Improving {LABELS[k].lower()} is estimated to lift your Momentum Score.",
            "impact_label": f"+{IMPACT_ESTIMATE[k]} {LABELS[k]}",
        }
        for k in weakest
    ]
    return db_repo.add_coach_items(biz["id"], items)


@router.post("/{business_id}/items/{item_id}/complete", response_model=CoachItemOut)
def mark_done(business_id: str, item_id: str, user: dict = Depends(get_current_user)):
    biz = get_owned_business(business_id, user)
    return db_repo.complete_coach_item(biz["id"], item_id)
