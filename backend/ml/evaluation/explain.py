"""
Artifact loader and local feature-contribution explainer for AttritionIQ.

Provides fast, deterministic per-prediction explanations using baseline-centered
sensitivity analysis on the fitted preprocessor + ANN model, plus global
importance loading from saved artifacts.
"""

import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import joblib
import numpy as np
import pandas as pd
from tensorflow import keras

from ml.schema import CATEGORICAL_VALUES, MODEL_FEATURES, NUMERIC_FEATURES

ARTIFACTS_DIR = Path(__file__).resolve().parents[1] / "artifacts"

# Neutral reference baseline for local perturbation explanations
DEFAULT_BASELINE: Dict[str, Any] = {
    "DailyRate": 800,
    "DistanceFromHome": 7,
    "Education": 3,
    "EnvironmentSatisfaction": 3,
    "HourlyRate": 65,
    "JobInvolvement": 3,
    "JobLevel": 2,
    "JobSatisfaction": 3,
    "MonthlyIncome": 4900,
    "MonthlyRate": 14200,
    "NumCompaniesWorked": 2,
    "PercentSalaryHike": 14,
    "PerformanceRating": 3,
    "RelationshipSatisfaction": 3,
    "StockOptionLevel": 1,
    "TotalWorkingYears": 10,
    "TrainingTimesLastYear": 3,
    "WorkLifeBalance": 3,
    "YearsAtCompany": 5,
    "YearsInCurrentRole": 3,
    "YearsSinceLastPromotion": 1,
    "YearsWithCurrManager": 3,
    "BusinessTravel": "Travel_Rarely",
    "Department": "Research & Development",
    "EducationField": "Life Sciences",
    "JobRole": "Research Scientist",
    "OverTime": "No",
}


def load_ml_artifacts() -> Tuple[keras.Model, Any, Dict[str, Any], Dict[str, Any]]:
    """Load the saved Keras ANN model, fitted preprocessor, metrics, and importance."""
    model_path = ARTIFACTS_DIR / "ann_model.keras"
    prep_path = ARTIFACTS_DIR / "preprocessor.joblib"
    metrics_path = ARTIFACTS_DIR / "metrics.json"
    imp_path = ARTIFACTS_DIR / "feature_importance.json"

    if not model_path.exists() or not prep_path.exists():
        raise FileNotFoundError(
            "Trained ML artifacts not found. Run `python -m ml.training.train_ann` first."
        )

    model = keras.models.load_model(model_path)
    preprocessor = joblib.load(prep_path)

    metrics: Dict[str, Any] = {}
    if metrics_path.exists():
        with open(metrics_path, "r", encoding="utf-8") as f:
            metrics = json.load(f)

    importance: Dict[str, Any] = {}
    if imp_path.exists():
        with open(imp_path, "r", encoding="utf-8") as f:
            importance = json.load(f)

    return model, preprocessor, metrics, importance


def classify_risk(probability: float, thresholds: Optional[Dict[str, Any]] = None) -> str:
    """Map predicted probability to Low / Medium / High using validation thresholds."""
    low_max = (thresholds or {}).get("low_risk_max", 0.35)
    med_max = (thresholds or {}).get("medium_risk_max", 0.65)
    if probability < low_max:
        return "Low"
    if probability < med_max:
        return "Medium"
    return "High"


def explain_single_prediction(
    record: Dict[str, Any],
    model: keras.Model,
    preprocessor: Any,
    top_k: int = 6,
) -> List[Dict[str, Any]]:
    """
    Estimate each feature's directional contribution to an individual prediction
    by comparing the model's output with and without replacing that feature
    by its neutral reference baseline.
    """
    ordered_record = {feat: record[feat] for feat in MODEL_FEATURES}
    base_df = pd.DataFrame([ordered_record])
    base_prob = float(model.predict(preprocessor.transform(base_df), verbose=0).ravel()[0])

    perturbed_rows: List[Dict[str, Any]] = []
    perturbed_features: List[str] = []

    for feat in MODEL_FEATURES:
        baseline_val = DEFAULT_BASELINE.get(feat)
        if baseline_val is None or ordered_record[feat] == baseline_val:
            continue
        row_copy = dict(ordered_record)
        row_copy[feat] = baseline_val
        perturbed_rows.append(row_copy)
        perturbed_features.append(feat)

    if not perturbed_rows:
        return []

    pert_df = pd.DataFrame(perturbed_rows)
    pert_probs = model.predict(preprocessor.transform(pert_df), verbose=0).ravel()

    contributions = []
    for feat, alt_prob in zip(perturbed_features, pert_probs):
        diff = base_prob - float(alt_prob)
        contributions.append(
            {
                "feature": feat,
                "value": ordered_record[feat],
                "contribution": round(diff, 4),
                "direction": "increases_risk" if diff >= 0 else "decreases_risk",
            }
        )

    contributions.sort(key=lambda x: abs(x["contribution"]), reverse=True)
    return contributions[:top_k]
