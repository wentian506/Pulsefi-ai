"""
Momentum Engine -- turns a series of historical Momentum Score snapshots
into a trend classification (Improving / Stable / Declining) and a
next-month projection, using simple linear regression over the recent window.
This intentionally stays interpretable (no black-box time-series model) so
the "why" behind a trend label is always a plain slope you can show the user.
"""
import numpy as np


def classify_trend(history: list[float], window: int = 4) -> str:
    """history: chronological list of momentum scores (oldest -> newest)."""
    if len(history) < 2:
        return "stable"
    recent = history[-window:]
    x = np.arange(len(recent))
    slope = np.polyfit(x, recent, 1)[0]
    if slope > 0.8:
        return "improving"
    if slope < -0.8:
        return "declining"
    return "stable"


def project_next(history: list[float], window: int = 4) -> tuple[float, float]:
    """Returns (projected_value, uncertainty_band) for the next period."""
    if len(history) < 2:
        last = history[-1] if history else 50.0
        return last, 3.0
    recent = history[-window:]
    x = np.arange(len(recent))
    slope, intercept = np.polyfit(x, recent, 1)
    projected = slope * len(recent) + intercept
    projected = float(np.clip(projected, 0, 100))
    residuals = recent - (slope * x + intercept)
    band = float(max(2.0, np.std(residuals) * 1.5))
    return round(projected, 1), round(band, 1)
