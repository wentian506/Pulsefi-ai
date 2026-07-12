"""
Inference + SHAP explainability layer.

Loads the models trained by train.py once per process and exposes
`compute_living_identity(features)` which returns every score PLUS, for
each score, the top SHAP-contributing features -- this is what lets the
API (and the "Living Financial Identity" screen) show *why* a score is
what it is instead of a black-box number.
"""
import os
import joblib
import numpy as np
import shap

from app.ml.synthetic_data import FEATURE_COLUMNS

MODELS_DIR = os.path.join(os.path.dirname(__file__), "models_store")

SCORE_TARGETS = [
    "stability", "growth", "cashflow", "digital",
    "compliance", "liquidity", "fraud_risk", "loan_readiness",
]

LABELS = {
    "stability": "Financial Stability", "growth": "Business Growth",
    "cashflow": "Cash Flow Health", "digital": "Digital Adoption",
    "compliance": "Compliance Score", "liquidity": "Liquidity Score",
    "fraud_risk": "Fraud Risk", "loan_readiness": "Loan Readiness",
}

# Human-readable name for each raw feature, used when composing "reason" text.
FEATURE_LABELS = {
    "revenue_growth_pct": "revenue growth",
    "revenue_variance_pct": "revenue volatility",
    "expense_ratio": "expense-to-revenue ratio",
    "gst_late_filings_2q": "late GST filings",
    "avg_filing_delay_days": "average filing delay",
    "digital_payment_pct": "share of digital payments",
    "current_ratio": "current ratio",
    "cash_reserve_days": "cash reserve buffer",
    "vendor_payment_delay_days": "vendor payment delay",
    "duplicate_invoice_rate": "duplicate invoice rate",
    "off_hours_txn_rate": "off-hours transaction rate",
    "upi_velocity_flag": "unusual UPI velocity",
    "gstin_mismatch_flag": "GSTIN mismatches",
    "months_operating": "business age",
}

# Rule-based suggestion bank keyed by (dimension, direction of the top driver).
SUGGESTIONS = {
    "stability": "Keep revenue variance low by diversifying your customer base across at least 3 major buyers.",
    "growth": "Reinvest surplus cash into inventory or marketing ahead of your next demand cycle.",
    "cashflow": "Stagger vendor payments across two cycles to smooth working-capital dips.",
    "digital": "Enable auto-reconciliation on your UPI handle to capture remaining cash-only sales.",
    "compliance": "Set a filing reminder 5 days before every GST due date to avoid late-filing penalties.",
    "liquidity": "Maintain a current ratio above 1.5x by holding a larger cash buffer through peak season.",
    "fraud_risk": "Run quarterly vendor KYC refreshes and flag invoices that repeat amount + date patterns.",
    "loan_readiness": "Apply for working-capital financing while your compliance and cash flow trend is upward.",
}

_models = {}
_explainers = {}
_loan_model = None
_fraud_model = None
_loan_explainer = None


def _load():
    """Lazy-load models on first use (keeps API cold-start fast)."""
    global _loan_model, _fraud_model, _loan_explainer
    if _models:
        return
    for target in SCORE_TARGETS:
        path = os.path.join(MODELS_DIR, f"score_{target}.pkl")
        if not os.path.exists(path):
            raise FileNotFoundError(
                f"Model for '{target}' not found at {path}. "
                f"Run `python -m app.ml.train` first."
            )
        model = joblib.load(path)
        _models[target] = model
        _explainers[target] = shap.TreeExplainer(model)

    _loan_model = joblib.load(os.path.join(MODELS_DIR, "loan_classifier.pkl"))
    _loan_explainer = shap.TreeExplainer(_loan_model)
    _fraud_model = joblib.load(os.path.join(MODELS_DIR, "fraud_classifier.pkl"))


def _status_for(target: str, value: float) -> str:
    """fraud_risk is inverted -- low is good."""
    if target == "fraud_risk":
        if value <= 25:
            return "strong"
        if value <= 55:
            return "moderate"
        return "risk"
    if value >= 75:
        return "strong"
    if value >= 50:
        return "moderate"
    return "risk"


def _top_factors(explainer, model, X_row, n=3):
    shap_values = explainer.shap_values(X_row)
    row = shap_values[0] if shap_values.ndim > 1 else shap_values
    order = np.argsort(-np.abs(row))[:n]
    factors = []
    for idx in order:
        feat = FEATURE_COLUMNS[idx]
        factors.append({
            "feature": FEATURE_LABELS.get(feat, feat),
            "raw_feature": feat,
            "impact": round(float(row[idx]), 3),
            "value": round(float(X_row.iloc[0, idx]), 2),
        })
    return factors


def _compose_reason(target: str, factors: list) -> str:
    if not factors:
        return "Not enough signal yet to explain this score confidently."
    top = factors[0]
    direction = "pushing this up" if top["impact"] > 0 else "pulling this down"
    reason = f"Your {top['feature']} is the strongest signal here, {direction}."
    if len(factors) > 1:
        second = factors[1]
        direction2 = "also helping" if second["impact"] > 0 else "also a drag"
        reason += f" {second['feature'].capitalize()} is {direction2}."
    return reason


def compute_living_identity(features: dict) -> dict:
    """
    features: dict matching FEATURE_COLUMNS (see synthetic_data.py).
    Returns a dict keyed by dimension -> {value, status, reason, confidence, suggestion, top_factors}
    plus an overall momentum_score (weighted average of the 8 dimensions,
    fraud_risk inverted since low fraud risk is good).
    """
    import pandas as pd
    _load()

    X_row = pd.DataFrame([features])[FEATURE_COLUMNS]

    result = {}
    for target in SCORE_TARGETS:
        model = _models[target]
        value = float(model.predict(X_row)[0])
        value = max(0.0, min(100.0, value))
        factors = _top_factors(_explainers[target], model, X_row)
        status = _status_for(target, value)
        # Confidence: derived from how concentrated the SHAP impact is on the
        # top feature (a clearer, more explainable prediction => higher stated confidence).
        total_impact = sum(abs(f["impact"]) for f in factors) or 1.0
        concentration = abs(factors[0]["impact"]) / total_impact if factors else 0.5
        confidence = round(min(97, 65 + concentration * 35), 1)

        result[target] = {
            "label": LABELS[target],
            "value": round(value, 1),
            "status": status,
            "reason": _compose_reason(target, factors),
            "confidence": confidence,
            "suggestion": SUGGESTIONS[target],
            "top_factors": factors,
        }

    weights = {
        "stability": 0.16, "growth": 0.14, "cashflow": 0.14, "digital": 0.12,
        "compliance": 0.14, "liquidity": 0.12, "fraud_risk": 0.08, "loan_readiness": 0.10,
    }
    momentum = 0.0
    for target, w in weights.items():
        v = result[target]["value"]
        v = (100 - v) if target == "fraud_risk" else v
        momentum += v * w
    result["momentum_score"] = round(momentum, 1)

    return result


def compute_loan_probability(features: dict) -> dict:
    import pandas as pd
    _load()
    X_row = pd.DataFrame([features])[FEATURE_COLUMNS]
    proba = float(_loan_model.predict_proba(X_row)[0, 1]) * 100
    factors = _top_factors(_loan_explainer, _loan_model, X_row, n=4)
    total = sum(abs(f["impact"]) for f in factors) or 1.0
    drivers = [
        {"label": f["feature"].capitalize(), "weight": round(abs(f["impact"]) / total * 100, 1)}
        for f in factors
    ]
    return {"probability": round(proba, 1), "drivers": drivers}


def compute_fraud_probability(features: dict) -> float:
    import pandas as pd
    _load()
    X_row = pd.DataFrame([features])[FEATURE_COLUMNS]
    return round(float(_fraud_model.predict_proba(X_row)[0, 1]) * 100, 1)
