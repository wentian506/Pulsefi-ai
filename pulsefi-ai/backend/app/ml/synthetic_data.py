"""
Synthetic MSME financial-behaviour dataset generator.

Because real GST/bank-statement data is sensitive and hard to obtain for a
hackathon build, we generate a statistically plausible synthetic dataset:
each row is one "business-month" with realistic feature correlations
(e.g. late GST filings pull compliance AND loan-readiness down together),
and every target score is produced by a transparent weighted formula plus
noise -- this keeps the trained models genuinely learnable (not random)
while making it obvious how to swap in real data later (see README).
"""
import numpy as np
import pandas as pd

FEATURE_COLUMNS = [
    "revenue_growth_pct",       # MoM revenue growth, %
    "revenue_variance_pct",     # volatility of last 6 months revenue
    "expense_ratio",            # expenses / revenue
    "gst_late_filings_2q",      # count of late GST filings in last 2 quarters
    "avg_filing_delay_days",    # average days late when late
    "digital_payment_pct",      # % of transactions via UPI/digital rails
    "current_ratio",            # current assets / current liabilities
    "cash_reserve_days",        # days of expenses covered by cash reserves
    "vendor_payment_delay_days",# average days late paying vendors
    "duplicate_invoice_rate",   # % of invoices flagged as near-duplicates
    "off_hours_txn_rate",       # % of transactions outside 8am-9pm
    "upi_velocity_flag",        # 1 if unusual burst of small UPI txns detected
    "gstin_mismatch_flag",      # 1 if any vendor GSTIN failed checksum/portal match
    "months_operating",         # business age in months (capped at 120)
]


def _clip(x, lo=0, hi=100):
    return np.clip(x, lo, hi)


def generate_dataset(n_samples: int = 6000, seed: int = 42) -> pd.DataFrame:
    """Returns a DataFrame with FEATURE_COLUMNS plus the 8 target scores,
    a binary `loan_approved` label and a binary `is_fraud` label."""
    rng = np.random.default_rng(seed)

    revenue_growth_pct = rng.normal(6, 8, n_samples)
    revenue_variance_pct = np.abs(rng.normal(10, 7, n_samples))
    expense_ratio = _clip(rng.normal(0.68, 0.15, n_samples), 0.3, 1.4)
    gst_late_filings_2q = rng.poisson(0.6, n_samples)
    avg_filing_delay_days = np.where(
        gst_late_filings_2q > 0, np.abs(rng.normal(4, 4, n_samples)), 0
    )
    digital_payment_pct = _clip(rng.normal(55, 22, n_samples), 0, 100)
    current_ratio = _clip(rng.normal(1.4, 0.5, n_samples), 0.2, 4)
    cash_reserve_days = _clip(rng.normal(45, 25, n_samples), 0, 200)
    vendor_payment_delay_days = _clip(rng.normal(8, 8, n_samples), 0, 60)
    duplicate_invoice_rate = _clip(rng.exponential(1.5, n_samples), 0, 20)
    off_hours_txn_rate = _clip(rng.exponential(3, n_samples), 0, 30)
    upi_velocity_flag = rng.binomial(1, 0.06, n_samples)
    gstin_mismatch_flag = rng.binomial(1, 0.05, n_samples)
    months_operating = _clip(rng.exponential(30, n_samples), 1, 120)

    df = pd.DataFrame({
        "revenue_growth_pct": revenue_growth_pct,
        "revenue_variance_pct": revenue_variance_pct,
        "expense_ratio": expense_ratio,
        "gst_late_filings_2q": gst_late_filings_2q,
        "avg_filing_delay_days": avg_filing_delay_days,
        "digital_payment_pct": digital_payment_pct,
        "current_ratio": current_ratio,
        "cash_reserve_days": cash_reserve_days,
        "vendor_payment_delay_days": vendor_payment_delay_days,
        "duplicate_invoice_rate": duplicate_invoice_rate,
        "off_hours_txn_rate": off_hours_txn_rate,
        "upi_velocity_flag": upi_velocity_flag,
        "gstin_mismatch_flag": gstin_mismatch_flag,
        "months_operating": months_operating,
    })

    noise = lambda scale=4: rng.normal(0, scale, n_samples)

    df["stability"] = _clip(
        75 - df.revenue_variance_pct * 1.6 + np.log1p(df.months_operating) * 3 + noise()
    )
    df["growth"] = _clip(50 + df.revenue_growth_pct * 2.3 + noise())
    df["cashflow"] = _clip(
        20 + df.current_ratio * 22 + df.cash_reserve_days * 0.25
        - df.vendor_payment_delay_days * 0.8 - (df.expense_ratio - 0.6) * 40 + noise()
    )
    df["digital"] = _clip(df.digital_payment_pct * 0.95 + noise(3))
    df["compliance"] = _clip(
        95 - df.gst_late_filings_2q * 9 - df.avg_filing_delay_days * 1.1 + noise()
    )
    df["liquidity"] = _clip(20 + df.current_ratio * 35 + df.cash_reserve_days * 0.2 + noise())
    df["fraud_risk"] = _clip(
        df.duplicate_invoice_rate * 4 + df.off_hours_txn_rate * 1.2
        + df.upi_velocity_flag * 25 + df.gstin_mismatch_flag * 30 + noise(3)
    )
    df["loan_readiness"] = _clip(
        0.24 * df.stability + 0.20 * df.compliance + 0.20 * df.cashflow
        + 0.14 * df.growth + 0.12 * df.liquidity + 0.10 * df.digital
        - 0.35 * df.fraud_risk / 2 + noise()
    )

    df["loan_approved"] = (df["loan_readiness"] > 60).astype(int)
    df["is_fraud"] = (df["fraud_risk"] > 55).astype(int)

    return df


if __name__ == "__main__":
    data = generate_dataset()
    print(data.describe().T)
    print(f"\nGenerated {len(data)} synthetic business-month records.")
