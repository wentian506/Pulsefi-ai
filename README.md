# PulseFi AI
### Living Financial Identity Platform for MSMEs

A full-stack fintech platform: React/Next.js frontend, FastAPI backend, real
XGBoost + SHAP-explained scoring models trained on a synthetic-but-realistic
MSME dataset, Postgres persistence, and Firebase Authentication + Storage —
built to deploy on Vercel (frontend) + Railway (backend) + Supabase
(database) + Firebase (auth/storage).

```
pulsefi-ai/
  backend/     FastAPI + XGBoost/SHAP + SQLAlchemy/Postgres + Firebase Admin (Auth+Storage) — deploys on Railway
  frontend/    Next.js 14 + TypeScript + Tailwind + Firebase client SDK — deploys on Vercel
  database/    schema.sql — the Postgres DDL (also auto-created on backend startup)
```

Each folder has its own detailed README (`backend/README.md`, and the
quick-start below for the frontend). This file focuses on running the
**whole system together** and then getting it onto a real URL.

---

## Quick start (local)

**1. Backend**
```bash
cd backend
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env                # fill in DATABASE_URL (Supabase) + Firebase creds — see backend/README.md
python -m app.ml.train               # trains the XGBoost models (~30-60s)
uvicorn app.main:app --reload --port 8000
```

**2. Frontend** (new terminal)
```bash
cd frontend
npm install
cp .env.local.example .env.local    # fill in NEXT_PUBLIC_FIREBASE_* + NEXT_PUBLIC_API_URL
npm run dev
```

Open **http://localhost:3000** → Register → you're in the real app, backed
by real models and a real database.

---

## What's real vs. what you need to provide

| Piece | Status |
|---|---|
| XGBoost models (8 score dimensions + loan + fraud classifiers) | ✅ Real, trains on synthetic data, retrains on your real data with one command |
| SHAP explainability | ✅ Real `shap.TreeExplainer` output, not canned text |
| OCR (Tesseract) | ✅ Real, default backend — Railway installs the system binary automatically |
| OCR (Google Vision) | ✅ Real integration, optional, needs *your* GCP service account |
| Postgres data layer | ✅ Real SQLAlchemy models + queries via `db_repo.py`, needs *your* Supabase (or any Postgres) connection string |
| Firebase Authentication | ✅ Real Admin SDK verification + client SDK login, needs *your* Firebase project |
| Firebase Storage (file uploads) | ✅ Real, uploaded documents get a real `storage_url` (`app/utils/storage.py`) |
| PDF report generation | ✅ Real ReportLab output |
| Fraud rules (duplicate invoice, GSTIN checksum, UPI velocity, off-hours) | ✅ Real, runs on data you pass in |
| Admin panel, voice assistant, offline mode, Hindi | 🔧 Not built — out of scope for this pass |

Nothing here calls out to a hosted "PulseFi backend" you don't control —
every credential slot in `.env` / `.env.local` is yours to fill in.

---

## Getting a live URL (~20-25 minutes)

I can't provision cloud accounts on your behalf (no network access from
where I generated this, and it shouldn't have your credentials anyway) —
but the path is fully mapped out:

- **`EASY_DEPLOY.md`** — a linear checklist for this exact stack: Vercel
  (frontend) → Firebase (auth/storage) → Supabase (database) → Railway
  (backend) → connect the two hosts. No decisions to make, check boxes as
  you go. Start here.
- **`setup-git.sh`** — run this first, it does the local git commands for you.

Unlike a serverless target, Railway runs your backend as a normal persistent
process — so there's no separate "train models locally and commit them"
step. `nixpacks.toml` installs Tesseract and trains the models automatically
on every deploy.

---

## Where to go from here

- Swap `backend/app/ml/synthetic_data.py`'s `generate_dataset()` for a loader
  over your real, labelled business-month data, then `python -m app.ml.train`
  again (Railway will pick this up automatically on your next push).
- Firebase Storage is already wired up (`backend/app/utils/storage.py`) —
  uploaded documents get a real `storage_url`, not just OCR'd and discarded.
- `backend/app/db_repo.py` is the entire data-access layer, one function per
  operation, all returning plain dicts. If you ever want to swap Postgres
  for something else, that's the one file to replace — the routers don't
  know or care what's underneath it.
