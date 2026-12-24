"""Automated tests for Phase 2: Dataset validation, preprocessing, and ML pipeline."""

from pathlib import Path
import pandas as pd
import pytest

from ml.schema import (
    MODEL_FEATURES,
    TARGET_COLUMN,
    validate_dataset_schema,
)
from ml.training.train_ann import (
    ARTIFACTS_DIR,
    DEFAULT_DATA_PATH,
    build_ann_model,
    build_preprocessor,
    select_validation_threshold,
)


def _sample_valid_dataframe(n_rows: int = 10) -> pd.DataFrame:
    rows = []
    for i in range(n_rows):
        rows.append(
            {
                "Age": 30 + i,
                "Attrition": "Yes" if i % 3 == 0 else "No",
                "BusinessTravel": "Travel_Rarely",
                "DailyRate": 800 + i * 10,
                "Department": "Research & Development",
                "DistanceFromHome": 5 + i,
                "Education": 3,
                "EducationField": "Life Sciences",
                "EmployeeCount": 1,
                "EmployeeNumber": 1000 + i,
                "EnvironmentSatisfaction": 3,
                "Gender": "Male" if i % 2 == 0 else "Female",
                "HourlyRate": 60,
                "JobInvolvement": 3,
                "JobLevel": 2,
                "JobRole": "Research Scientist",
                "JobSatisfaction": 3,
                "MaritalStatus": "Married",
                "MonthlyIncome": 5000 + i * 100,
                "MonthlyRate": 15000,
                "NumCompaniesWorked": 2,
                "Over18": "Y",
                "OverTime": "Yes" if i % 2 == 0 else "No",
                "PercentSalaryHike": 13,
                "PerformanceRating": 3,
                "RelationshipSatisfaction": 3,
                "StandardHours": 80,
                "StockOptionLevel": 1,
                "TotalWorkingYears": 8,
                "TrainingTimesLastYear": 3,
                "WorkLifeBalance": 3,
                "YearsAtCompany": 4,
                "YearsInCurrentRole": 2,
                "YearsSinceLastPromotion": 1,
                "YearsWithCurrManager": 2,
            }
        )
    return pd.DataFrame(rows)


def test_validate_dataset_schema_valid():
    df = _sample_valid_dataframe()
    report = validate_dataset_schema(df, require_target=True)
    assert report["is_valid"] is True
    assert report["missing_required_columns"] == []
    assert "EmployeeCount" in report["constant_columns"]


def test_validate_dataset_schema_missing_column():
    df = _sample_valid_dataframe().drop(columns=["MonthlyIncome"])
    report = validate_dataset_schema(df, require_target=True)
    assert report["is_valid"] is False
    assert "MonthlyIncome" in report["missing_required_columns"]


def test_preprocessor_and_ann_shape():
    df = _sample_valid_dataframe(12)
    X = df[MODEL_FEATURES]
    preprocessor = build_preprocessor()
    X_proc = preprocessor.fit_transform(X)
    assert X_proc.shape[0] == 12
    assert X_proc.shape[1] >= len(MODEL_FEATURES)

    model = build_ann_model(input_dim=X_proc.shape[1])
    preds = model.predict(X_proc, verbose=0)
    assert preds.shape == (12, 1)
    assert (preds >= 0.0).all() and (preds <= 1.0).all()


def test_threshold_selection():
    import numpy as np

    y_val = np.array([0, 0, 0, 1, 1, 1])
    probs = np.array([0.1, 0.2, 0.3, 0.6, 0.8, 0.9])
    thr, info = select_validation_threshold(y_val, probs)
    assert 0.25 <= thr <= 0.75
    assert info["low_risk_max"] < info["medium_risk_max"]


@pytest.mark.skipif(
    not (ARTIFACTS_DIR / "ann_model.keras").exists(),
    reason="Trained artifacts not yet generated locally.",
)
def test_saved_artifacts_load_and_predict():
    from ml.evaluation.explain import explain_single_prediction, load_ml_artifacts

    model, preprocessor, metrics, importance = load_ml_artifacts()
    assert "ann" in metrics and "logistic_regression" in metrics
    assert len(importance.get("global_importance", [])) == len(MODEL_FEATURES)

    sample = _sample_valid_dataframe(1).iloc[0].to_dict()
    X_df = pd.DataFrame([{k: sample[k] for k in MODEL_FEATURES}])
    prob = float(model.predict(preprocessor.transform(X_df), verbose=0).ravel()[0])
    assert 0.0 <= prob <= 1.0

    explanation = explain_single_prediction(sample, model, preprocessor)
    assert isinstance(explanation, list)
