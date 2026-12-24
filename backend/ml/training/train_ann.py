"""
Offline training pipeline for AttritionIQ.

Trains a TensorFlow/Keras Artificial Neural Network (ANN) and a Logistic Regression
baseline on the IBM HR Analytics Employee Attrition dataset using a shared
ColumnTransformer preprocessing pipeline, stratified train/val/test splits,
class-weight balancing, EarlyStopping, validation-based threshold selection,
permutation/SHAP explainability, and fairness auditing.
"""

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Tuple

import joblib
import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.utils.class_weight import compute_class_weight
import tensorflow as tf
from tensorflow import keras

from ml.schema import (
    CATEGORICAL_FEATURES,
    MODEL_FEATURES,
    NUMERIC_FEATURES,
    SENSITIVE_FEATURES,
    TARGET_COLUMN,
    validate_dataset_schema,
)

BASE_DIR = Path(__file__).resolve().parents[2]
DEFAULT_DATA_PATH = BASE_DIR / "data" / "WA_Fn-UseC_-HR-Employee-Attrition.csv"
ARTIFACTS_DIR = BASE_DIR / "ml" / "artifacts"
MODEL_VERSION = "1.0.0"
RANDOM_STATE = 42


def set_reproducibility(seed: int = RANDOM_STATE) -> None:
    """Fix random seeds for reproducible splits and weight initialization."""
    np.random.seed(seed)
    tf.random.set_seed(seed)


def build_preprocessor() -> ColumnTransformer:
    """Build the Scikit-learn ColumnTransformer for numeric and categorical features."""
    numeric_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )
    categorical_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            (
                "encoder",
                OneHotEncoder(handle_unknown="ignore", sparse_output=False),
            ),
        ]
    )
    return ColumnTransformer(
        transformers=[
            ("num", numeric_pipeline, NUMERIC_FEATURES),
            ("cat", categorical_pipeline, CATEGORICAL_FEATURES),
        ],
        remainder="drop",
    )


def build_ann_model(input_dim: int) -> keras.Model:
    """Construct the Keras ANN architecture specified for AttritionIQ."""
    model = keras.Sequential(
        [
            keras.layers.Input(shape=(input_dim,)),
            keras.layers.Dense(64, activation="relu"),
            keras.layers.Dropout(0.3),
            keras.layers.Dense(32, activation="relu"),
            keras.layers.Dropout(0.2),
            keras.layers.Dense(1, activation="sigmoid"),
        ]
    )
    model.compile(
        optimizer=keras.optimizers.Adam(learning_rate=0.001),
        loss="binary_crossentropy",
        metrics=["accuracy", keras.metrics.AUC(name="auc")],
    )
    return model


def select_validation_threshold(
    y_val: np.ndarray, val_probs: np.ndarray
) -> Tuple[float, Dict[str, float]]:
    """
    Choose the classification threshold on validation probabilities by maximizing F1-score,
    and define Low / Medium / High risk cutoffs without touching the test set.
    """
    best_threshold = 0.5
    best_f1 = -1.0
    for thr in np.arange(0.25, 0.76, 0.05):
        preds = (val_probs >= thr).astype(int)
        score = f1_score(y_val, preds, zero_division=0)
        if score > best_f1:
            best_f1 = score
            best_threshold = float(round(thr, 2))

    low_max = round(max(0.25, best_threshold - 0.15), 2)
    high_min = round(min(0.80, best_threshold + 0.15), 2)
    thresholds = {
        "decision_threshold": best_threshold,
        "low_risk_max": low_max,
        "medium_risk_max": high_min,
        "selection_method": "Validation F1-score maximization",
    }
    return best_threshold, thresholds


def evaluate_binary_classifier(
    y_true: np.ndarray, probs: np.ndarray, threshold: float
) -> Dict[str, Any]:
    """Compute classification metrics, confusion matrix, and downsampled ROC curve."""
    preds = (probs >= threshold).astype(int)
    cm = confusion_matrix(y_true, preds).tolist()
    fpr, tpr, _ = roc_curve(y_true, probs)

    # Downsample ROC points for clean JSON serialization
    step = max(1, len(fpr) // 50)
    roc_points = [
        {"fpr": round(float(f), 4), "tpr": round(float(t), 4)}
        for f, t in zip(fpr[::step], tpr[::step])
    ]
    if roc_points[-1]["fpr"] != 1.0 or roc_points[-1]["tpr"] != 1.0:
        roc_points.append({"fpr": 1.0, "tpr": 1.0})

    return {
        "accuracy": round(float(accuracy_score(y_true, preds)), 4),
        "precision": round(float(precision_score(y_true, preds, zero_division=0)), 4),
        "recall": round(float(recall_score(y_true, preds, zero_division=0)), 4),
        "f1_score": round(float(f1_score(y_true, preds, zero_division=0)), 4),
        "roc_auc": round(float(roc_auc_score(y_true, probs)), 4),
        "confusion_matrix": cm,
        "roc_curve": roc_points,
    }


def compute_fairness_audit(
    sensitive_test: pd.DataFrame,
    y_true: np.ndarray,
    probs: np.ndarray,
    threshold: float,
) -> Dict[str, Any]:
    """
    Evaluate group-level prediction rates and recall on sensitive features
    (excluded from model inputs) for Responsible AI auditing.
    """
    preds = (probs >= threshold).astype(int)
    audit_df = sensitive_test.copy().reset_index(drop=True)
    audit_df["y_true"] = y_true
    audit_df["y_pred"] = preds
    audit_df["prob"] = probs

    if "Age" in audit_df.columns:
        audit_df["AgeGroup"] = pd.cut(
            audit_df["Age"],
            bins=[17, 29, 39, 49, 100],
            labels=["18-29", "30-39", "40-49", "50+"],
        ).astype(str)

    audit_results: Dict[str, Any] = {}
    for col in [c for c in ["Gender", "MaritalStatus", "AgeGroup"] if c in audit_df.columns]:
        groups = []
        for group_val, grp in audit_df.groupby(col):
            groups.append(
                {
                    "group": str(group_val),
                    "count": int(len(grp)),
                    "positive_prediction_rate": round(float(grp["y_pred"].mean()), 4),
                    "actual_attrition_rate": round(float(grp["y_true"].mean()), 4),
                    "mean_predicted_probability": round(float(grp["prob"].mean()), 4),
                }
            )
        audit_results[col] = groups
    return audit_results


class PreprocessedANNWrapper(BaseEstimator, ClassifierMixin):
    """Sklearn-compatible classifier wrapper so permutation_importance operates on raw 27 features."""

    _estimator_type = "classifier"

    def __init__(self, preprocessor: ColumnTransformer, model: keras.Model) -> None:
        self.preprocessor = preprocessor
        self.model = model
        self.classes_ = np.array([0, 1])

    def fit(self, X: pd.DataFrame, y: np.ndarray) -> "PreprocessedANNWrapper":
        self.classes_ = np.array([0, 1])
        return self

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        probs = self.predict_proba(X)[:, 1]
        return (probs >= 0.5).astype(int)

    def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
        X_proc = self.preprocessor.transform(X)
        pos_probs = self.model.predict(X_proc, verbose=0).ravel()
        return np.column_stack([1.0 - pos_probs, pos_probs])


def train_and_save(data_path: Path = DEFAULT_DATA_PATH) -> Dict[str, Any]:
    """Execute the full training, evaluation, explainability, and artifact saving pipeline."""
    set_reproducibility()
    if not data_path.exists():
        raise FileNotFoundError(f"Dataset not found at {data_path}")

    raw_df = pd.read_csv(data_path)
    validation = validate_dataset_schema(raw_df, require_target=True)
    if not validation["is_valid"]:
        raise ValueError(
            f"Dataset validation failed: missing {validation['missing_required_columns']}"
        )

    df = raw_df.drop_duplicates().copy()
    df = df[df[TARGET_COLUMN].isin(["Yes", "No"])].copy()

    X = df[MODEL_FEATURES].copy()
    y = (df[TARGET_COLUMN] == "Yes").astype(int).to_numpy()
    sensitive_cols_present = [c for c in SENSITIVE_FEATURES if c in df.columns]
    sensitive_df = df[sensitive_cols_present].copy()

    # Stratified 70% train / 15% validation / 15% test split
    X_train, X_temp, y_train, y_temp, _, sens_temp = train_test_split(
        X, y, sensitive_df, test_size=0.30, stratify=y, random_state=RANDOM_STATE
    )
    X_val, X_test, y_val, y_test, _, sens_test = train_test_split(
        X_temp,
        y_temp,
        sens_temp,
        test_size=0.50,
        stratify=y_temp,
        random_state=RANDOM_STATE,
    )

    preprocessor = build_preprocessor()
    X_train_proc = preprocessor.fit_transform(X_train)
    X_val_proc = preprocessor.transform(X_val)
    X_test_proc = preprocessor.transform(X_test)

    classes = np.array([0, 1])
    weights = compute_class_weight(
        class_weight="balanced", classes=classes, y=y_train
    )
    class_weight_dict = {0: float(weights[0]), 1: float(weights[1])}

    ann_model = build_ann_model(input_dim=X_train_proc.shape[1])
    early_stopping = keras.callbacks.EarlyStopping(
        monitor="val_loss", patience=10, restore_best_weights=True
    )

    history = ann_model.fit(
        X_train_proc,
        y_train,
        validation_data=(X_val_proc, y_val),
        epochs=100,
        batch_size=32,
        class_weight=class_weight_dict,
        callbacks=[early_stopping],
        verbose=1,
    )

    val_probs = ann_model.predict(X_val_proc, verbose=0).ravel()
    decision_threshold, thresholds = select_validation_threshold(y_val, val_probs)

    ann_test_probs = ann_model.predict(X_test_proc, verbose=0).ravel()
    ann_metrics = evaluate_binary_classifier(
        y_test, ann_test_probs, decision_threshold
    )

    # Logistic Regression Baseline
    lr_model = LogisticRegression(
        class_weight="balanced", max_iter=1000, random_state=RANDOM_STATE
    )
    lr_model.fit(X_train_proc, y_train)
    lr_test_probs = lr_model.predict_proba(X_test_proc)[:, 1]
    lr_metrics = evaluate_binary_classifier(y_test, lr_test_probs, 0.5)

    # Global Permutation Importance on validation set (no test leakage)
    wrapper = PreprocessedANNWrapper(preprocessor, ann_model)
    perm_result = permutation_importance(
        wrapper,
        X_val,
        y_val,
        scoring="roc_auc",
        n_repeats=5,
        random_state=RANDOM_STATE,
    )
    importance_list = sorted(
        [
            {
                "feature": feat,
                "importance_mean": round(float(mean), 5),
                "importance_std": round(float(std), 5),
            }
            for feat, mean, std in zip(
                MODEL_FEATURES,
                perm_result.importances_mean,
                perm_result.importances_std,
            )
        ],
        key=lambda item: item["importance_mean"],
        reverse=True,
    )

    fairness_audit = compute_fairness_audit(
        sens_test, y_test, ann_test_probs, decision_threshold
    )

    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    ann_model.save(ARTIFACTS_DIR / "ann_model.keras")
    joblib.dump(preprocessor, ARTIFACTS_DIR / "preprocessor.joblib")
    joblib.dump(lr_model, ARTIFACTS_DIR / "lr_baseline.joblib")

    training_history = {
        "loss": [round(float(v), 4) for v in history.history.get("loss", [])],
        "val_loss": [round(float(v), 4) for v in history.history.get("val_loss", [])],
        "accuracy": [round(float(v), 4) for v in history.history.get("accuracy", [])],
        "val_accuracy": [
            round(float(v), 4) for v in history.history.get("val_accuracy", [])
        ],
    }

    metrics_payload = {
        "model_version": MODEL_VERSION,
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "dataset": {
            "filename": data_path.name,
            "total_rows": int(len(df)),
            "train_rows": int(len(X_train)),
            "val_rows": int(len(X_val)),
            "test_rows": int(len(X_test)),
            "actual_attrition_rate": round(float(y.mean()), 4),
            "feature_count_raw": len(MODEL_FEATURES),
            "feature_count_encoded": int(X_train_proc.shape[1]),
        },
        "thresholds": thresholds,
        "ann": ann_metrics,
        "logistic_regression": lr_metrics,
        "training_history": training_history,
        "fairness_audit": fairness_audit,
    }

    importance_payload = {
        "model_version": MODEL_VERSION,
        "method": "Permutation Importance (ROC-AUC on Validation Set)",
        "global_importance": importance_list,
    }

    with open(ARTIFACTS_DIR / "metrics.json", "w", encoding="utf-8") as f:
        json.dump(metrics_payload, f, indent=2)

    with open(ARTIFACTS_DIR / "feature_importance.json", "w", encoding="utf-8") as f:
        json.dump(importance_payload, f, indent=2)

    print(f"Training complete. Artifacts saved to {ARTIFACTS_DIR}")
    print(f"ANN Test ROC-AUC: {ann_metrics['roc_auc']} | F1: {ann_metrics['f1_score']}")
    print(
        f"LR  Test ROC-AUC: {lr_metrics['roc_auc']} | F1: {lr_metrics['f1_score']}"
    )
    return metrics_payload


if __name__ == "__main__":
    train_and_save()
