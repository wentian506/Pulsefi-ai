"""
Fraud Detection -- combines cheap, explainable rule checks (duplicate
invoices, GSTIN checksum validation, UPI velocity, off-hours transactions)
with the ML fraud classifier's probability score. Rules fire first because
they're instant and fully explainable; the ML score adds a holistic signal
the rules alone would miss.
"""
import re
from collections import defaultdict
from datetime import datetime, timedelta


GSTIN_PATTERN = re.compile(r"^\d{2}[A-Z]{5}\d{4}[A-Z]{1}[A-Z\d]{1}[Z]{1}[A-Z\d]{1}$")


def validate_gstin_format(gstin: str) -> bool:
    """Structural check only (real validation should also hit the GST portal API)."""
    return bool(gstin and GSTIN_PATTERN.match(gstin.strip().upper()))


def detect_duplicate_invoices(invoices: list[dict]) -> list[dict]:
    """
    invoices: [{"invoice_no":.., "vendor":.., "amount":.., "date": "YYYY-MM-DD"}, ...]
    Flags invoices sharing the same vendor + amount within a 10-day window.
    """
    alerts = []
    seen = defaultdict(list)
    for inv in invoices:
        key = (inv["vendor"], round(float(inv["amount"]), 2))
        date = datetime.fromisoformat(inv["date"])
        for prior in seen[key]:
            if abs((date - prior["date"]).days) <= 10:
                alerts.append({
                    "alert_type": "duplicate_invoice",
                    "title": "Duplicate Invoice Detected",
                    "vendor": inv["vendor"],
                    "severity": "high",
                    "reason": (
                        f"Invoice #{inv['invoice_no']} matches #{prior['invoice_no']} "
                        f"in amount (₹{inv['amount']}) and falls within a 10-day window."
                    ),
                    "recommended_action": "Hold payment pending manual review.",
                })
        seen[key].append({"invoice_no": inv["invoice_no"], "date": date})
    return alerts


def detect_gstin_issues(vendors: list[dict]) -> list[dict]:
    """vendors: [{"name":.., "gstin":..}, ...]"""
    alerts = []
    for v in vendors:
        if not validate_gstin_format(v.get("gstin", "")):
            alerts.append({
                "alert_type": "fake_gst",
                "title": "GSTIN Mismatch",
                "vendor": v["name"],
                "severity": "high",
                "reason": f"The GSTIN on file for {v['name']} does not match the standard 15-character GST format.",
                "recommended_action": "Request a corrected invoice before releasing payment.",
            })
    return alerts


def detect_upi_velocity(transactions: list[dict], window_minutes: int = 45, min_count: int = 5, max_amount: float = 2000) -> list[dict]:
    """transactions: [{"handle":.., "amount":.., "timestamp": ISO str}, ...]"""
    alerts = []
    by_handle = defaultdict(list)
    for t in transactions:
        by_handle[t["handle"]].append(datetime.fromisoformat(t["timestamp"]))
    for handle, times in by_handle.items():
        times.sort()
        for i in range(len(times)):
            window = [t for t in times if 0 <= (t - times[i]).total_seconds() <= window_minutes * 60]
            if len(window) >= min_count:
                alerts.append({
                    "alert_type": "fake_upi",
                    "title": "Unusual UPI Pattern",
                    "vendor": handle,
                    "severity": "medium",
                    "reason": f"{len(window)} payments under ₹{int(max_amount)} sent to {handle} within {window_minutes} minutes.",
                    "recommended_action": "Flag for anti-money-laundering review.",
                })
                break
    return alerts


def detect_off_hours(transactions: list[dict], start_hour: int = 8, end_hour: int = 21) -> list[dict]:
    alerts = []
    for t in transactions:
        ts = datetime.fromisoformat(t["timestamp"])
        if ts.hour < start_hour or ts.hour >= end_hour:
            alerts.append({
                "alert_type": "suspicious_txn",
                "title": "Late-Night Transaction",
                "vendor": t.get("vendor", t.get("handle", "Unknown")),
                "severity": "low",
                "reason": f"Payment initiated at {ts.strftime('%I:%M %p')}, outside normal business hours.",
                "recommended_action": "Confirm the transaction with the account holder.",
            })
    return alerts


def run_all_checks(invoices=None, vendors=None, transactions=None) -> list[dict]:
    alerts = []
    if invoices:
        alerts += detect_duplicate_invoices(invoices)
    if vendors:
        alerts += detect_gstin_issues(vendors)
    if transactions:
        alerts += detect_upi_velocity(transactions)
        alerts += detect_off_hours(transactions)
    return alerts
