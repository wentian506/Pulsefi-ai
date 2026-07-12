"""
PulseFi AI — FastAPI entrypoint.

Deployment target: Railway (a persistent server, not serverless) + Supabase
(Postgres) + Firebase (Auth + Storage). Railway's Nixpacks build installs
system packages (Tesseract for OCR) and can run the ML training step at
build time -- see backend/nixpacks.toml.

Run locally with:
    uvicorn app.main:app --reload --port 8000

Interactive API docs: http://localhost:8000/docs
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import engine, Base
from app.routers import business, identity, upload, loan, fraud, coach, dashboard, reports

# Import models so they're registered on Base before create_all runs.
from app.models import db_models  # noqa: F401

app = FastAPI(
    title="PulseFi AI API",
    description="Living Financial Identity Platform for MSMEs — explainable AI scoring, "
                 "fraud detection, and loan-readiness prediction.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_ORIGIN, "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    # For production, prefer Alembic migrations over create_all. This keeps
    # local/dev and hackathon-scale deploys to a single command, though --
    # Supabase's dashboard can also run database/schema.sql directly if
    # you'd rather review the DDL before it touches your database.
    Base.metadata.create_all(bind=engine)


@app.get("/")
def root():
    return {"service": "PulseFi AI API", "status": "ok", "docs": "/docs"}


@app.get("/health")
def health():
    return {"status": "healthy"}


app.include_router(business.router)
app.include_router(identity.router)
app.include_router(upload.router)
app.include_router(loan.router)
app.include_router(fraud.router)
app.include_router(coach.router)
app.include_router(dashboard.router)
app.include_router(reports.router)
