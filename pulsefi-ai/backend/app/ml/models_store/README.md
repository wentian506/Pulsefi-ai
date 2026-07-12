# About this folder

This is where `python -m app.ml.train` saves the trained XGBoost models
(`score_*.pkl`, `loan_classifier.pkl`, `fraud_classifier.pkl`,
`feature_columns.pkl`). It's empty in the repo by default — `.gitignore`
excludes `*.pkl` here because trained models are build output, not source.

**On Railway, you don't need to do anything.** `backend/nixpacks.toml`
runs `python -m app.ml.train` automatically as part of every deploy, so the
models are freshly trained and ready before the server starts.

## For local development

```bash
cd backend
pip install -r requirements.txt
python -m app.ml.train          # writes the .pkl files into this folder
uvicorn app.main:app --reload
```

Re-run the training step whenever you change `synthetic_data.py` (or swap
it for a loader over real data) — the `.pkl` files aren't tracked in git,
so each environment (your laptop, Railway) trains its own copy.
