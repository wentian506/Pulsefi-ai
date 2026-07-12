# PulseFi AI — Backend (FastAPI on Railway + Supabase + Firebase)

Real ML (XGBoost + SHAP), real Postgres (via Supabase), real Firebase Auth
+ Storage. Runs as a normal persistent server — no serverless cold-starts,
no bundle-size limits, no missing system binaries.

## Architecture

```
app/
  main.py               FastAPI app + router wiring + DB startup hook
  config.py              env-driven settings
  database.py             SQLAlchemy engine/session (Postgres via Supabase)
  firebase_init.py        initializes the Firebase Admin SDK once (Auth + Storage share it)
  auth.py                 Firebase ID-token verification -> Postgres user row
  db_repo.py               the entire data-access layer (SQLAlchemy queries, plain dict returns)
  models/
    db_models.py            SQLAlchemy ORM models (mirrors database/schema.sql)
    schemas.py              Pydantic request/response contracts
  ml/
    synthetic_data.py       training data generator (swap for real data)
    train.py                 trains XGBoost models -> models_store/*.pkl
    predict.py                loads models, runs SHAP, composes explanations
    feature_builder.py        raw inputs (OCR / simulator) -> model feature vector
    momentum_engine.py        trend classification + next-month projection
    fraud_detection.py        rule-based checks (duplicate invoice, GSTIN, UPI velocity, off-hours)
  ocr/
    ocr_service.py          Tesseract (default) / Google Vision (optional) text extraction
  routers/                   one file per screen's API surface
  utils/
    pdf_report.py            ReportLab PDF generation
    storage.py                Firebase Storage upload helper
nixpacks.toml                 tells Railway to install Tesseract + train models at build time
```

## 1. Install (local dev)

```bash
cd backend
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
```

Tesseract is the default OCR backend, so also install the system binary:
`apt install tesseract-ocr` (Linux) or `brew install tesseract` (Mac).
Railway installs this automatically for you via `nixpacks.toml` — this step
is only for running the API on your own machine.

## 2. Configure

```bash
cp .env.example .env
```

- **Database** — [supabase.com](https://supabase.com) → New Project → once
  it's provisioned, go to **Project Settings → Database → Connection
  string (URI)** → paste into `DATABASE_URL`.
- **Firebase** — Console → Project Settings → Service Accounts → Generate new
  private key → save as `backend/firebase-service-account.json` (matches the
  default `FIREBASE_SERVICE_ACCOUNT_PATH`). Enable **Authentication** (Google
  + Email/Password sign-in) and grab a **Storage** bucket name for
  `FIREBASE_STORAGE_BUCKET`. Firestore is not used in this build.

## 3. Train the ML models

```bash
python -m app.ml.train
```

Generates a synthetic-but-statistically-realistic MSME dataset and trains one
XGBoost regressor per Living Financial Identity dimension plus a loan-approval
classifier and a fraud classifier, saved to `app/ml/models_store/*.pkl`.

On Railway this happens automatically on every deploy (see `nixpacks.toml`),
so you only need to run it by hand for local development.

**To use real data instead of synthetic:** replace `generate_dataset()` in
`app/ml/synthetic_data.py` with a loader over your own labelled business-month
table, then re-run `python -m app.ml.train`.

## 4. Run locally

```bash
uvicorn app.main:app --reload --port 8000
```

API docs: http://localhost:8000/docs. The startup hook creates all tables
in your Supabase database automatically the first time it connects — no
separate migration step needed (though `database/schema.sql` is there if
you'd rather review/run the DDL by hand).

## 5. Deploy to Railway

See `../EASY_DEPLOY.md` at the repo root for the full click-by-click
walkthrough. Short version: point a Railway service at this `backend/`
folder (Settings → Root Directory), set the env vars from `.env`, and it
builds + trains + deploys on every push automatically via `nixpacks.toml`.
