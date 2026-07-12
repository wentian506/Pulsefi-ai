"""
Trains one XGBoost regressor per Living Financial Identity dimension, plus a
loan-approval classifier and a fraud classifier, on the synthetic dataset.

Run with:
    python -m app.ml.train

Produces app/ml/models_store/*.pkl -- loaded at inference time by predict.py.
Swap `synthetic_data.generate_dataset()` for a loader over your real,
labelled business-month table and re-run this script to retrain on real data;
nothing else in the codebase needs to change.
"""
import os
import joblib
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, roc_auc_score
from xgboost import XGBRegressor, XGBClassifier

from app.ml.synthetic_data import generate_dataset, FEATURE_COLUMNS

MODELS_DIR = os.path.join(os.path.dirname(__file__), "models_store")
os.makedirs(MODELS_DIR, exist_ok=True)

SCORE_TARGETS = [
    "stability", "growth", "cashflow", "digital",
    "compliance", "liquidity", "fraud_risk", "loan_readiness",
]


def train_score_models(df):
    """One lightweight XGBRegressor per score dimension -- keeping them
    separate (rather than one multi-output model) is what makes clean,
    dimension-specific SHAP explanations possible."""
    X = df[FEATURE_COLUMNS]
    models = {}
    for target in SCORE_TARGETS:
        y = df[target]
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        model = XGBRegressor(
            n_estimators=180, max_depth=4, learning_rate=0.08,
            subsample=0.85, colsample_bytree=0.85, random_state=42,
        )
        model.fit(X_train, y_train)
        mae = mean_absolute_error(y_test, model.predict(X_test))
        print(f"  [{target:15s}] MAE={mae:5.2f}")
        joblib.dump(model, os.path.join(MODELS_DIR, f"score_{target}.pkl"))
        models[target] = model
    return models


def train_loan_classifier(df):
    X = df[FEATURE_COLUMNS]
    y = df["loan_approved"]
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    model = XGBClassifier(
        n_estimators=200, max_depth=4, learning_rate=0.08,
        subsample=0.85, colsample_bytree=0.85, random_state=42, eval_metric="logloss",
    )
    model.fit(X_train, y_train)
    auc = roc_auc_score(y_test, model.predict_proba(X_test)[:, 1])
    print(f"  [loan_approved  ] AUC={auc:5.3f}")
    joblib.dump(model, os.path.join(MODELS_DIR, "loan_classifier.pkl"))
    return model


def train_fraud_classifier(df):
    X = df[FEATURE_COLUMNS]
    y = df["is_fraud"]
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    model = XGBClassifier(
        n_estimators=200, max_depth=4, learning_rate=0.08,
        subsample=0.85, colsample_bytree=0.85, random_state=42, eval_metric="logloss",
        scale_pos_weight=max(1.0, (y_train == 0).sum() / max(1, (y_train == 1).sum())),
    )
    model.fit(X_train, y_train)
    auc = roc_auc_score(y_test, model.predict_proba(X_test)[:, 1])
    print(f"  [is_fraud       ] AUC={auc:5.3f}")
    joblib.dump(model, os.path.join(MODELS_DIR, "fraud_classifier.pkl"))
    return model


if __name__ == "__main__":
    print("Generating synthetic training data...")
    df = generate_dataset(n_samples=8000)

    print("\nTraining per-dimension score models:")
    train_score_models(df)

    print("\nTraining loan approval classifier:")
    train_loan_classifier(df)

    print("\nTraining fraud classifier:")
    train_fraud_classifier(df)

    joblib.dump(FEATURE_COLUMNS, os.path.join(MODELS_DIR, "feature_columns.pkl"))
    print(f"\nAll models saved to {MODELS_DIR}")
