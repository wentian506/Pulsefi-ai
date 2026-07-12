"""Loan Readiness gauge + What-If Simulator."""
from fastapi import APIRouter, Depends

from app.auth import get_current_user
from app.models.schemas import SimulatorInput
from app.ml.predict import compute_loan_probability, compute_living_identity
from app.ml.feature_builder import ensure_complete, apply_simulator
from app.routers.business import get_owned_business

router = APIRouter(prefix="/api", tags=["loan"])


@router.get("/loan/{business_id}")
def get_loan_readiness(business_id: str, user: dict = Depends(get_current_user)):
    biz = get_owned_business(business_id, user)
    features = ensure_complete(biz.get("latest_features") or {})
    return compute_loan_probability(features)


@router.post("/simulator/{business_id}")
def run_simulator(business_id: str, payload: SimulatorInput, user: dict = Depends(get_current_user)):
    biz = get_owned_business(business_id, user)
    base_features = ensure_complete(biz.get("latest_features") or {})
    current_identity = compute_living_identity(base_features)

    simulated_features = apply_simulator(
        base_features,
        gst_on_time=payload.gst_filing_on_time,
        monthly_revenue=payload.monthly_revenue,
        monthly_expenses=payload.monthly_expenses,
        digital_payment_pct=payload.digital_payment_pct,
        inventory_turnover_days=payload.inventory_turnover_days,
    )
    predicted_identity = compute_living_identity(simulated_features)
    predicted_loan = compute_loan_probability(simulated_features)

    improvement_pct = round(
        ((predicted_identity["momentum_score"] - current_identity["momentum_score"])
         / max(1.0, current_identity["momentum_score"])) * 100, 1
    )

    return {
        "current_score": current_identity["momentum_score"],
        "predicted_score": predicted_identity["momentum_score"],
        "improvement_pct": improvement_pct,
        "loan_probability": predicted_loan["probability"],
    }
