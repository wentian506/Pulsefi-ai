"""Generates and returns the downloadable PDF report."""
from fastapi import APIRouter, Depends
from fastapi.responses import Response

from app.auth import get_current_user
from app import db_repo
from app.ml.predict import compute_living_identity, compute_loan_probability
from app.ml.feature_builder import ensure_complete
from app.ml.momentum_engine import classify_trend, project_next
from app.utils.pdf_report import build_report_pdf
from app.routers.business import get_owned_business

router = APIRouter(prefix="/api/reports", tags=["reports"])


@router.get("/{business_id}/pdf")
def download_report(business_id: str, user: dict = Depends(get_current_user)):
    biz = get_owned_business(business_id, user)
    features = ensure_complete(biz.get("latest_features") or {})
    identity = compute_living_identity(features)
    loan = compute_loan_probability(features)

    scores = [identity["momentum_score"]]
    trend = classify_trend(scores)
    projected, band = project_next(scores)
    momentum = {"current_score": identity["momentum_score"], "trend": trend,
                "projected_next": projected, "projected_range": band}

    fraud_alerts = [
        {"title": a["title"], "severity": a["severity"], "reason": a["reason"], "recommended_action": a["recommended_action"]}
        for a in db_repo.list_fraud_alerts(biz["id"]) if not a.get("resolved")
    ]
    coach_items = [
        {"title": c["title"], "why": c["why"], "impact_label": c["impact_label"]}
        for c in db_repo.get_open_coach_items(biz["id"])
    ]

    pdf_bytes = build_report_pdf(
        business={"name": biz["name"], "gstin": biz.get("gstin")},
        identity=identity, momentum=momentum, loan=loan,
        fraud_alerts=fraud_alerts, coach_items=coach_items,
    )
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="pulsefi-report-{biz["name"]}.pdf"'},
    )
