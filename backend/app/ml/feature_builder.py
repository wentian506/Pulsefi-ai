"""
Bridges raw, messy real-world inputs (OCR output, simulator sliders) into
the clean numeric feature vector the ML models expect (FEATURE_COLUMNS).

DEFAULT_FEATURES seeds a brand-new business with plausible numbers so every
screen has something meaningful to show immediately after signup, before
any documents have been uploaded -- exactly like the dummy data in the
frontend prototype, but here it's flowing through the real models.
"""
from app.ml.synthetic_data import FEATURE_COLUMNS

DEFAULT_FEATURES = {
    "revenue_growth_pct": 8.5,
    "revenue_variance_pct": 9.0,
    "expense_ratio": 0.69,
    "gst_late_filings_2q": 1,
    "avg_filing_delay_days": 3,
    "digital_payment_pct": 71.0,
    "current_ratio": 1.8,
    "cash_reserve_days": 52.0,
    "vendor_payment_delay_days": 9.0,
    "duplicate_invoice_rate": 1.0,
    "off_hours_txn_rate": 2.0,
    "upi_velocity_flag": 0,
    "gstin_mismatch_flag": 0,
    "months_operating": 38.0,
}


def apply_document_signal(features: dict, doc_type: str, ocr_data: dict) -> dict:
    """
    Nudges the feature vector based on a newly processed document.
    Kept intentionally simple/transparent (a real system would aggregate
    over a rolling window of many documents rather than nudge on each one).
    """
    f = dict(features)

    if doc_type == "gst_pdf":
        # An on-time-looking GST filing slightly improves the compliance signal.
        f["gst_late_filings_2q"] = max(0, f.get("gst_late_filings_2q", 0) - 0.2)
        f["avg_filing_delay_days"] = max(0, f.get("avg_filing_delay_days", 0) * 0.9)

    elif doc_type in ("invoice_pdf", "invoice_image"):
        if ocr_data.get("payment_status") == "overdue":
            f["vendor_payment_delay_days"] = f.get("vendor_payment_delay_days", 0) + 2

    elif doc_type == "upi_screenshot":
        f["digital_payment_pct"] = min(100, f.get("digital_payment_pct", 50) + 1.5)

    elif doc_type == "bank_statement":
        f["cash_reserve_days"] = f.get("cash_reserve_days", 30) + 1

    return f


def apply_simulator(features: dict, gst_on_time: bool, monthly_revenue: float,
                     monthly_expenses: float, digital_payment_pct: float,
                     inventory_turnover_days: int) -> dict:
    """Maps What-If Simulator sliders onto the model's feature space."""
    f = dict(features)
    f["gst_late_filings_2q"] = 0 if gst_on_time else max(1, f.get("gst_late_filings_2q", 1))
    f["avg_filing_delay_days"] = 0 if gst_on_time else f.get("avg_filing_delay_days", 4)
    f["expense_ratio"] = min(1.4, monthly_expenses / max(1.0, monthly_revenue))
    f["digital_payment_pct"] = max(0, min(100, digital_payment_pct))
    # Faster inventory turnover -> slightly better cash reserve days.
    f["cash_reserve_days"] = max(0, f.get("cash_reserve_days", 30) + (30 - inventory_turnover_days) * 0.3)
    return f


def ensure_complete(features: dict) -> dict:
    """Fills any missing keys with DEFAULT_FEATURES so the model never sees NaNs."""
    return {col: features.get(col, DEFAULT_FEATURES[col]) for col in FEATURE_COLUMNS}
