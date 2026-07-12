"""
SQL data layer (Postgres via Supabase) -- same role firestore_db.py played
in the Vercel+Firestore build, with identical function signatures, so every
router calls `db_repo.xxx(...)` the same way regardless of which backing
store is underneath. Swapping between them is a one-line import change, not
a router rewrite.

Every helper returns plain dicts (with an "id" key) rather than ORM objects,
since that's what both FastAPI's Pydantic response models and the frontend
expect anyway -- and it keeps this module a clean boundary: nothing outside
db_repo.py needs to know SQLAlchemy exists.

Each function opens and closes its own short-lived session. For a handful
of low-traffic hackathon-scale endpoints this is simpler than threading a
session through FastAPI's dependency system, and every connection is
returned to the pool immediately rather than held for a request's lifetime.
"""
from datetime import datetime, timezone

from fastapi import HTTPException

from app.database import SessionLocal
from app.models.db_models import (
    User, Business, Document, ScoreSnapshot, MomentumHistory,
    FraudAlert, CoachRecommendation, Report,
)


def _serialize(obj) -> dict:
    return {c.name: getattr(obj, c.name) for c in obj.__table__.columns}


def now():
    """Public wrapper -- routers use this rather than reaching into datetime directly."""
    return datetime.now(timezone.utc)


# ---------------------------------------------------------------------------
# Users
# ---------------------------------------------------------------------------
def get_or_create_user(firebase_uid: str, email: str, name: str) -> dict:
    with SessionLocal() as session:
        user = session.query(User).filter(User.firebase_uid == firebase_uid).first()
        if user is None:
            user = User(firebase_uid=firebase_uid, email=email, name=name, role="owner")
            session.add(user)
            session.commit()
            session.refresh(user)
        return _serialize(user)


# ---------------------------------------------------------------------------
# Businesses
# ---------------------------------------------------------------------------
def create_business(user_id: str, name: str, gstin, sector, location, latest_features: dict) -> dict:
    with SessionLocal() as session:
        biz = Business(
            user_id=user_id, name=name, gstin=gstin, sector=sector,
            location=location, latest_features=latest_features,
        )
        session.add(biz)
        session.commit()
        session.refresh(biz)
        return _serialize(biz)


def list_businesses_for_user(user_id: str) -> list[dict]:
    with SessionLocal() as session:
        rows = session.query(Business).filter(Business.user_id == user_id).all()
        return [_serialize(r) for r in rows]


def get_business(business_id: str) -> dict | None:
    with SessionLocal() as session:
        biz = session.query(Business).filter(Business.id == business_id).first()
        return _serialize(biz) if biz else None


def get_owned_business_or_404(business_id: str, user_id: str) -> dict:
    biz = get_business(business_id)
    if not biz or biz.get("user_id") != user_id:
        raise HTTPException(status_code=404, detail="Business not found.")
    return biz


def update_business_features(business_id: str, features: dict) -> None:
    with SessionLocal() as session:
        session.query(Business).filter(Business.id == business_id).update({"latest_features": features})
        session.commit()


# ---------------------------------------------------------------------------
# Documents
# ---------------------------------------------------------------------------
def add_document(business_id: str, doc_type: str, filename: str) -> dict:
    with SessionLocal() as session:
        doc = Document(business_id=business_id, doc_type=doc_type, filename=filename, status="processing")
        session.add(doc)
        session.commit()
        session.refresh(doc)
        return _serialize(doc)


def update_document(business_id: str, doc_id: str, **fields) -> None:
    with SessionLocal() as session:
        (session.query(Document)
         .filter(Document.id == doc_id, Document.business_id == business_id)
         .update(fields))
        session.commit()


def list_documents(business_id: str) -> list[dict]:
    with SessionLocal() as session:
        rows = (session.query(Document)
                .filter(Document.business_id == business_id)
                .order_by(Document.uploaded_at.desc()).all())
        return [_serialize(r) for r in rows]


# ---------------------------------------------------------------------------
# Score snapshots
# ---------------------------------------------------------------------------
def add_score_snapshot(business_id: str, snapshot: dict) -> dict:
    with SessionLocal() as session:
        snap = ScoreSnapshot(business_id=business_id, **snapshot)
        session.add(snap)
        session.commit()
        session.refresh(snap)
        return _serialize(snap)


# ---------------------------------------------------------------------------
# Momentum history
# ---------------------------------------------------------------------------
def add_momentum_point(business_id: str, month_label: str, score: float, trend: str) -> dict:
    with SessionLocal() as session:
        mh = MomentumHistory(business_id=business_id, month_label=month_label, score=score, trend=trend)
        session.add(mh)
        session.commit()
        session.refresh(mh)
        return _serialize(mh)


def list_momentum(business_id: str) -> list[dict]:
    with SessionLocal() as session:
        rows = (session.query(MomentumHistory)
                .filter(MomentumHistory.business_id == business_id)
                .order_by(MomentumHistory.created_at.asc()).all())
        return [_serialize(r) for r in rows]


# ---------------------------------------------------------------------------
# Fraud alerts
# ---------------------------------------------------------------------------
def add_fraud_alerts(business_id: str, alerts: list[dict]) -> list[dict]:
    with SessionLocal() as session:
        saved = [FraudAlert(business_id=business_id, **alert) for alert in alerts]
        session.add_all(saved)
        session.commit()
        for row in saved:
            session.refresh(row)
        return [_serialize(row) for row in saved]


def list_fraud_alerts(business_id: str) -> list[dict]:
    with SessionLocal() as session:
        rows = (session.query(FraudAlert)
                .filter(FraudAlert.business_id == business_id)
                .order_by(FraudAlert.created_at.desc()).all())
        return [_serialize(r) for r in rows]


def count_open_fraud_alerts(business_id: str) -> int:
    with SessionLocal() as session:
        return (session.query(FraudAlert)
                .filter(FraudAlert.business_id == business_id, FraudAlert.resolved == False)  # noqa: E712
                .count())


def resolve_fraud_alert(business_id: str, alert_id: str) -> dict | None:
    with SessionLocal() as session:
        fa = (session.query(FraudAlert)
              .filter(FraudAlert.id == alert_id, FraudAlert.business_id == business_id).first())
        if not fa:
            return None
        fa.resolved = True
        session.commit()
        session.refresh(fa)
        return _serialize(fa)


# ---------------------------------------------------------------------------
# Coach recommendations
# ---------------------------------------------------------------------------
def get_open_coach_items(business_id: str) -> list[dict]:
    with SessionLocal() as session:
        rows = (session.query(CoachRecommendation)
                .filter(CoachRecommendation.business_id == business_id, CoachRecommendation.status == "open")
                .all())
        return [_serialize(r) for r in rows]


def add_coach_items(business_id: str, items: list[dict]) -> list[dict]:
    with SessionLocal() as session:
        saved = [CoachRecommendation(business_id=business_id, status="open", **item) for item in items]
        session.add_all(saved)
        session.commit()
        for row in saved:
            session.refresh(row)
        return [_serialize(row) for row in saved]


def complete_coach_item(business_id: str, item_id: str) -> dict | None:
    with SessionLocal() as session:
        rec = (session.query(CoachRecommendation)
               .filter(CoachRecommendation.id == item_id, CoachRecommendation.business_id == business_id).first())
        if not rec:
            return None
        rec.status = "done"
        session.commit()
        session.refresh(rec)
        return _serialize(rec)


# ---------------------------------------------------------------------------
# Reports (metadata only -- the PDF bytes themselves are streamed, not stored)
# ---------------------------------------------------------------------------
def log_report_generated(business_id: str, file_url: str) -> dict:
    with SessionLocal() as session:
        rep = Report(business_id=business_id, file_url=file_url)
        session.add(rep)
        session.commit()
        session.refresh(rep)
        return _serialize(rep)
