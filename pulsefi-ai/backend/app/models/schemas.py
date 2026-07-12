"""
Pydantic request/response schemas — the API's public contract.
"""
from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel


class BusinessCreate(BaseModel):
    name: str
    gstin: Optional[str] = None
    sector: Optional[str] = None
    location: Optional[str] = None


class BusinessOut(BusinessCreate):
    id: str
    created_at: datetime
    model_config = {"from_attributes": True}


class ScoreDetail(BaseModel):
    label: str
    value: float
    status: str  # strong | moderate | risk
    reason: str
    confidence: float
    suggestion: str
    top_factors: List[Dict[str, Any]] = []  # SHAP-derived: [{"feature": "...", "impact": 0.12}, ...]


class LivingIdentityOut(BaseModel):
    momentum_score: float
    stability: ScoreDetail
    growth: ScoreDetail
    cashflow: ScoreDetail
    digital: ScoreDetail
    compliance: ScoreDetail
    liquidity: ScoreDetail
    fraud_risk: ScoreDetail
    loan_readiness: ScoreDetail


class MomentumPoint(BaseModel):
    month_label: str
    score: float
    trend: str


class MomentumOut(BaseModel):
    current_score: float
    trend: str
    projected_next: float
    projected_range: float
    history: List[MomentumPoint]


class SimulatorInput(BaseModel):
    gst_filing_on_time: bool
    monthly_revenue: float
    monthly_expenses: float
    digital_payment_pct: float
    inventory_turnover_days: int


class SimulatorOut(BaseModel):
    current_score: float
    predicted_score: float
    improvement_pct: float
    loan_probability: float


class FraudAlertOut(BaseModel):
    id: str
    alert_type: str
    title: str
    vendor: Optional[str]
    severity: str
    reason: str
    recommended_action: str
    resolved: bool
    created_at: datetime
    model_config = {"from_attributes": True}


class CoachItemOut(BaseModel):
    id: str
    title: str
    why: str
    impact_label: str
    status: str
    model_config = {"from_attributes": True}


class DocumentOut(BaseModel):
    id: str
    doc_type: str
    filename: str
    status: str
    ocr_data: Optional[Dict[str, Any]]
    uploaded_at: datetime
    model_config = {"from_attributes": True}
