"""
train_model.py
---------------
Trains a Random Forest classifier that predicts whether a donor is currently
eligible to donate blood, based on their health profile.

Run this once (or whenever you want to retrain) with:
    python ml/train_model.py

It saves two files into ml/:
    - eligibility_model.pkl  (the trained model)
    - feature_importance.json (for showing "why" on the results page)
"""

import json
import os
import sys

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ml.generate_data import generate_dataset  # noqa: E402

FEATURES = [
    "age", "weight", "hemoglobin", "days_since_last_donation",
    "has_chronic_condition", "has_recent_illness",
]

MODEL_PATH = os.path.join(os.path.dirname(__file__), "eligibility_model.pkl")
IMPORTANCE_PATH = os.path.join(os.path.dirname(__file__), "feature_importance.json")


def train():
    df = generate_dataset()
    X = df[FEATURES]
    y = df["eligible"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    model = RandomForestClassifier(
        n_estimators=200,
        max_depth=8,
        min_samples_leaf=5,
        random_state=42,
    )
    model.fit(X_train, y_train)

    preds = model.predict(X_test)
    acc = accuracy_score(y_test, preds)
    print(f"Test accuracy: {acc:.3f}\n")
    print(classification_report(y_test, preds, target_names=["Not Eligible", "Eligible"]))

    joblib.dump(model, MODEL_PATH)
    print(f"\nModel saved -> {MODEL_PATH}")

    importance = dict(zip(FEATURES, model.feature_importances_.round(4).tolist()))
    importance = dict(sorted(importance.items(), key=lambda kv: kv[1], reverse=True))
    with open(IMPORTANCE_PATH, "w") as f:
        json.dump(importance, f, indent=2)
    print(f"Feature importance saved -> {IMPORTANCE_PATH}")
    print(importance)


if __name__ == "__main__":
    train()
