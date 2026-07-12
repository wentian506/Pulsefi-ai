"""Aggregated dashboard payload: KPIs + everything the top-level screen needs
in one round trip."""
from fastapi import APIRouter, Depends

from app.auth import get_current_user
from app import db_repo
from app.ml.predict import compute_living_identity, compute_loan_probability
from app.ml.feature_builder import ensure_complete
from app.ml.momentum_engine import classify_trend
from app.routers.business import get_owned_business

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/{business_id}")
def get_dashboard(business_id: str, user: dict = Depends(get_current_user)):
    biz = get_owned_business(business_id, user)
    features = ensure_complete(biz.get("latest_features") or {})
    identity = compute_living_identity(features)
    loan = compute_loan_probability(features)

    history_rows = db_repo.list_momentum(biz["id"])
    scores = [r["score"] for r in history_rows] or [identity["momentum_score"]]
    trend = classify_trend(scores)

    open_alerts = db_repo.count_open_fraud_alerts(biz["id"])

    return {
        "business": {"name": biz["name"], "gstin": biz.get("gstin"), "sector": biz.get("sector")},
        "momentum_score": identity["momentum_score"],
        "trend": trend,
        "loan_probability": loan["probability"],
        "risk_level": identity["fraud_risk"]["status"],
        "open_fraud_alerts": open_alerts,
        "kpis": {
            # Illustrative rupee figures derived from the feature vector so
            # the dashboard has concrete numbers even pre-upload; replace
            # with real ledger aggregates once bank-statement ingestion is wired up.
            "revenue_lakh": round(18 + features["revenue_growth_pct"] * 0.6, 1),
            "expenses_lakh": round(12 + features["expense_ratio"] * 8, 1),
            "profit_lakh": round(
                (18 + features["revenue_growth_pct"] * 0.6) - (12 + features["expense_ratio"] * 8), 1
            ),
            "cashflow_lakh": round(features["cash_reserve_days"] * 0.08, 1),
        },
        "identity_summary": {
            k: {"value": identity[k]["value"], "status": identity[k]["status"]}
            for k in ["stability", "growth", "cashflow", "digital", "compliance", "liquidity", "fraud_risk", "loan_readiness"]
        },
    }
