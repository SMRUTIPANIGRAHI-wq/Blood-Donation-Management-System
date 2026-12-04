"""
predict.py
----------
Loads the trained eligibility model and exposes a single function,
predict_eligibility(), that app.py calls from the /predict route.
"""

import json
import os
from datetime import datetime, timedelta

import joblib
import pandas as pd

MODEL_PATH = os.path.join(os.path.dirname(__file__), "eligibility_model.pkl")
IMPORTANCE_PATH = os.path.join(os.path.dirname(__file__), "feature_importance.json")

FEATURES = [
    "age", "weight", "hemoglobin", "days_since_last_donation",
    "has_chronic_condition", "has_recent_illness",
]

_model = None
_importance = None


def _load():
    global _model, _importance
    if _model is None:
        if not os.path.exists(MODEL_PATH):
            raise FileNotFoundError(
                "Model not found. Run `python ml/train_model.py` first."
            )
        _model = joblib.load(MODEL_PATH)
        with open(IMPORTANCE_PATH) as f:
            _importance = json.load(f)
    return _model, _importance


def predict_eligibility(age, weight, hemoglobin, days_since_last_donation,
                         has_chronic_condition, has_recent_illness):
    """
    Returns a dict with:
        eligible (bool), confidence (0-100 float),
        next_eligible_date (str or None),
        top_factors (list of (feature, importance) tuples)
    """
    model, importance = _load()

    row = pd.DataFrame([{
        "age": age,
        "weight": weight,
        "hemoglobin": hemoglobin,
        "days_since_last_donation": days_since_last_donation,
        "has_chronic_condition": int(has_chronic_condition),
        "has_recent_illness": int(has_recent_illness),
    }])[FEATURES]

    proba = model.predict_proba(row)[0]  # [P(not eligible), P(eligible)]
    pred = model.predict(row)[0]
    confidence = round(float(proba[pred]) * 100, 1)

    next_eligible_date = None
    if not pred:
        if days_since_last_donation != -1 and days_since_last_donation < 90:
            days_left = 90 - days_since_last_donation
            next_eligible_date = (
                datetime.now() + timedelta(days=days_left)
            ).strftime("%d %b %Y")

    top_factors = list(importance.items())[:3]

    return {
        "eligible": bool(pred),
        "confidence": confidence,
        "next_eligible_date": next_eligible_date,
        "top_factors": top_factors,
    }
