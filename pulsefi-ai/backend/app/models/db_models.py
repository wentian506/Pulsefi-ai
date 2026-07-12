"""
SQLAlchemy ORM models — the PostgreSQL (Supabase) schema for PulseFi AI.
Mirrors database/schema.sql (kept in sync manually; see that file for the
raw DDL if you prefer to provision the DB outside of `Base.metadata.create_all`).
"""
import uuid
from datetime import datetime

from sqlalchemy import (
    Column, String, Float, Boolean, DateTime, ForeignKey, Text, JSON
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.database import Base


def gen_uuid():
    return str(uuid.uuid4())


class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    firebase_uid = Column(String, unique=True, nullable=False, index=True)
    email = Column(String, unique=True, nullable=False)
    name = Column(String, nullable=False)
    role = Column(String, default="owner")  # owner | admin
    created_at = Column(DateTime, default=datetime.utcnow)

    businesses = relationship("Business", back_populates="owner", cascade="all, delete-orphan")


class Business(Base):
    __tablename__ = "businesses"

    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    user_id = Column(UUID(as_uuid=False), ForeignKey("users.id"), nullable=False)
    name = Column(String, nullable=False)
    gstin = Column(String, nullable=True)
    sector = Column(String, nullable=True)
    location = Column(String, nullable=True)
    # Current feature vector fed to the ML models (see app/ml/synthetic_data.FEATURE_COLUMNS).
    # Seeded with plausible defaults on creation, then nudged by each processed document
    # and by the What-If Simulator. This is what compute_living_identity() reads.
    latest_features = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    owner = relationship("User", back_populates="businesses")
    documents = relationship("Document", back_populates="business", cascade="all, delete-orphan")
    score_snapshots = relationship("ScoreSnapshot", back_populates="business", cascade="all, delete-orphan")
    momentum_history = relationship("MomentumHistory", back_populates="business", cascade="all, delete-orphan")
    fraud_alerts = relationship("FraudAlert", back_populates="business", cascade="all, delete-orphan")
    coach_recommendations = relationship("CoachRecommendation", back_populates="business", cascade="all, delete-orphan")
    reports = relationship("Report", back_populates="business", cascade="all, delete-orphan")


class Document(Base):
    """An uploaded GST/invoice/bank-statement/etc. file and its OCR output."""
    __tablename__ = "documents"

    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    business_id = Column(UUID(as_uuid=False), ForeignKey("businesses.id"), nullable=False)
    doc_type = Column(String, nullable=False)  # gst_pdf | invoice_pdf | invoice_image | upi_screenshot | bank_statement | aa_data | epfo_statement
    filename = Column(String, nullable=False)
    storage_url = Column(String, nullable=True)  # Firebase Storage URL
    ocr_data = Column(JSON, nullable=True)        # structured fields extracted by the OCR module
    status = Column(String, default="processing")  # processing | processed | failed
    uploaded_at = Column(DateTime, default=datetime.utcnow)

    business = relationship("Business", back_populates="documents")


class ScoreSnapshot(Base):
    """One point-in-time computation of the full Living Financial Identity."""
    __tablename__ = "score_snapshots"

    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    business_id = Column(UUID(as_uuid=False), ForeignKey("businesses.id"), nullable=False)

    momentum_score = Column(Float, nullable=False)
    stability = Column(Float, nullable=False)
    growth = Column(Float, nullable=False)
    cashflow = Column(Float, nullable=False)
    digital = Column(Float, nullable=False)
    compliance = Column(Float, nullable=False)
    liquidity = Column(Float, nullable=False)
    fraud_risk = Column(Float, nullable=False)
    loan_readiness = Column(Float, nullable=False)

    # Full explainability payload: { "<dimension>": {"reason":..,"confidence":..,"suggestion":..,"top_factors":[...]} }
    explainability = Column(JSON, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)

    business = relationship("Business", back_populates="score_snapshots")


class MomentumHistory(Base):
    __tablename__ = "momentum_history"

    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    business_id = Column(UUID(as_uuid=False), ForeignKey("businesses.id"), nullable=False)
    month_label = Column(String, nullable=False)
    score = Column(Float, nullable=False)
    trend = Column(String, nullable=False)  # improving | stable | declining
    created_at = Column(DateTime, default=datetime.utcnow)

    business = relationship("Business", back_populates="momentum_history")


class FraudAlert(Base):
    __tablename__ = "fraud_alerts"

    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    business_id = Column(UUID(as_uuid=False), ForeignKey("businesses.id"), nullable=False)
    alert_type = Column(String, nullable=False)  # duplicate_invoice | fake_gst | fake_upi | fake_vendor | suspicious_txn
    title = Column(String, nullable=False)
    vendor = Column(String, nullable=True)
    severity = Column(String, nullable=False)  # high | medium | low
    reason = Column(Text, nullable=False)
    recommended_action = Column(Text, nullable=False)
    resolved = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    business = relationship("Business", back_populates="fraud_alerts")


class CoachRecommendation(Base):
    __tablename__ = "coach_recommendations"

    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    business_id = Column(UUID(as_uuid=False), ForeignKey("businesses.id"), nullable=False)
    title = Column(String, nullable=False)
    why = Column(Text, nullable=False)
    impact_label = Column(String, nullable=False)  # e.g. "+4 Compliance"
    status = Column(String, default="open")  # open | done
    created_at = Column(DateTime, default=datetime.utcnow)

    business = relationship("Business", back_populates="coach_recommendations")


class Report(Base):
    __tablename__ = "reports"

    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    business_id = Column(UUID(as_uuid=False), ForeignKey("businesses.id"), nullable=False)
    file_url = Column(String, nullable=False)
    generated_at = Column(DateTime, default=datetime.utcnow)

    business = relationship("Business", back_populates="reports")
