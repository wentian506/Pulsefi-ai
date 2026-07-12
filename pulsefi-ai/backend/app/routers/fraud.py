"""Fraud Detection screen: rule-based checks + ML fraud probability, persisted as alerts."""
from fastapi import APIRouter, Depends, Body

from app.auth import get_current_user
from app import db_repo
from app.models.schemas import FraudAlertOut
from app.ml.fraud_detection import run_all_checks
from app.ml.predict import compute_fraud_probability
from app.ml.feature_builder import ensure_complete
from app.routers.business import get_owned_business

router = APIRouter(prefix="/api/fraud", tags=["fraud"])


@router.get("/{business_id}", response_model=list[FraudAlertOut])
def list_alerts(business_id: str, user: dict = Depends(get_current_user)):
    biz = get_owned_business(business_id, user)
    return db_repo.list_fraud_alerts(biz["id"])


@router.get("/{business_id}/score")
def fraud_score(business_id: str, user: dict = Depends(get_current_user)):
    """The ML-model fraud probability (0-100) driving the Fraud Risk dimension."""
    biz = get_owned_business(business_id, user)
    features = ensure_complete(biz.get("latest_features") or {})
    return {"fraud_probability": compute_fraud_probability(features)}


@router.post("/{business_id}/scan", response_model=list[FraudAlertOut])
def run_scan(
    business_id: str,
    invoices: list[dict] = Body(default=[]),
    vendors: list[dict] = Body(default=[]),
    transactions: list[dict] = Body(default=[]),
    user: dict = Depends(get_current_user),
):
    """
    Runs the rule-based fraud checks over supplied invoices/vendors/transactions
    (normally pulled from parsed documents) and persists any new alerts.
    """
    biz = get_owned_business(business_id, user)
    found = run_all_checks(invoices=invoices, vendors=vendors, transactions=transactions)
    return db_repo.add_fraud_alerts(biz["id"], found)


@router.post("/{business_id}/alerts/{alert_id}/resolve", response_model=FraudAlertOut)
def resolve_alert(business_id: str, alert_id: str, user: dict = Depends(get_current_user)):
    biz = get_owned_business(business_id, user)
    return db_repo.resolve_fraud_alert(biz["id"], alert_id)
