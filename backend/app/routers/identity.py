"""Living Financial Identity, Momentum Score, and Financial Health Radar all
read from the same underlying compute_living_identity() call."""
from fastapi import APIRouter, Depends

from app.auth import get_current_user
from app import db_repo
from app.ml.predict import compute_living_identity
from app.ml.feature_builder import ensure_complete
from app.ml.momentum_engine import classify_trend, project_next
from app.routers.business import get_owned_business

router = APIRouter(prefix="/api", tags=["identity"])


@router.get("/identity/{business_id}")
def get_identity(business_id: str, user: dict = Depends(get_current_user)):
    biz = get_owned_business(business_id, user)
    features = ensure_complete(biz.get("latest_features") or {})
    identity = compute_living_identity(features)

    db_repo.add_score_snapshot(biz["id"], {
        "momentum_score": identity["momentum_score"],
        "stability": identity["stability"]["value"],
        "growth": identity["growth"]["value"],
        "cashflow": identity["cashflow"]["value"],
        "digital": identity["digital"]["value"],
        "compliance": identity["compliance"]["value"],
        "liquidity": identity["liquidity"]["value"],
        "fraud_risk": identity["fraud_risk"]["value"],
        "loan_readiness": identity["loan_readiness"]["value"],
        "explainability": identity,
    })
    db_repo.add_momentum_point(
        biz["id"],
        month_label=db_repo.now().strftime("%b"),
        score=identity["momentum_score"],
        trend="pending",
    )

    return identity


@router.get("/momentum/{business_id}")
def get_momentum(business_id: str, user: dict = Depends(get_current_user)):
    biz = get_owned_business(business_id, user)
    rows = db_repo.list_momentum(biz["id"])

    if rows:
        scores = [r["score"] for r in rows]
    else:
        features = ensure_complete(biz.get("latest_features") or {})
        scores = [compute_living_identity(features)["momentum_score"]]

    trend = classify_trend(scores)
    projected, band = project_next(scores)

    history = (
        [{"month_label": r["month_label"], "score": r["score"], "trend": trend} for r in rows]
        or [{"month_label": "Now", "score": scores[-1], "trend": trend}]
    )

    return {
        "current_score": scores[-1],
        "trend": trend,
        "projected_next": projected,
        "projected_range": band,
        "history": history,
    }
