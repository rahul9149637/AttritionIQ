"""Singleton ML inference service that loads saved artifacts once at startup."""

from typing import Any, Dict, List, Optional
import pandas as pd

from app.config import logger
from ml.evaluation.explain import (
    classify_risk,
    explain_single_prediction,
    load_ml_artifacts,
)
from ml.schema import MODEL_FEATURES

LIMITATIONS_NOTICE = (
    "This estimate is based on historical IBM HR patterns and statistical associations. "
    "It does not know an employee's personal intentions and may be less reliable for roles "
    "or circumstances underrepresented in training data."
)

RESPONSIBLE_HR_GUIDANCE = (
    "Use only for voluntary, human-reviewed organizational support (such as workload review, "
    "career growth discussions, or retention surveys). Never use predictions to fire, reject, "
    "penalize, or automatically rank employees."
)


class MLService:
    """Holds the loaded Keras ANN model, fitted preprocessor, metrics, and importance."""

    def __init__(self) -> None:
        self.model: Optional[Any] = None
        self.preprocessor: Optional[Any] = None
        self.metrics: Dict[str, Any] = {}
        self.importance: Dict[str, Any] = {}
        self.loaded: bool = False

    def load(self) -> None:
        try:
            model, preprocessor, metrics, importance = load_ml_artifacts()
            self.model = model
            self.preprocessor = preprocessor
            self.metrics = metrics
            self.importance = importance
            self.loaded = True
            logger.info("ML artifacts loaded successfully (version=%s)", self.model_version)
        except FileNotFoundError as exc:
            self.loaded = False
            logger.warning("ML artifacts not loaded: %s", exc)

    @property
    def model_version(self) -> str:
        return str(self.metrics.get("model_version", "1.0.0"))

    @property
    def thresholds(self) -> Dict[str, Any]:
        return self.metrics.get(
            "thresholds",
            {
                "decision_threshold": 0.5,
                "low_risk_max": 0.35,
                "medium_risk_max": 0.65,
            },
        )

    def ensure_loaded(self) -> None:
        if not self.loaded:
            self.load()
        if not self.loaded or self.model is None or self.preprocessor is None:
            raise RuntimeError(
                "Trained ML model artifacts are not available. Run `python -m ml.training.train_ann` first."
            )

    def predict_single(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        self.ensure_loaded()
        ordered = {feat: payload[feat] for feat in MODEL_FEATURES}
        df = pd.DataFrame([ordered])
        X_proc = self.preprocessor.transform(df)
        prob = float(self.model.predict(X_proc, verbose=0).ravel()[0])

        threshold = float(self.thresholds.get("decision_threshold", 0.5))
        predicted_label = "Yes" if prob >= threshold else "No"
        risk_category = classify_risk(prob, self.thresholds)
        top_factors = explain_single_prediction(ordered, self.model, self.preprocessor, top_k=6)

        return {
            "probability": round(prob, 4),
            "predicted_label": predicted_label,
            "risk_category": risk_category,
            "decision_threshold": threshold,
            "model_version": self.model_version,
            "top_factors": top_factors,
            "limitations": LIMITATIONS_NOTICE,
            "responsible_guidance": RESPONSIBLE_HR_GUIDANCE,
        }

    def predict_batch(self, records: List[Dict[str, Any]]) -> Dict[str, Any]:
        self.ensure_loaded()
        ordered_rows = [{feat: r[feat] for feat in MODEL_FEATURES} for r in records]
        df = pd.DataFrame(ordered_rows)
        X_proc = self.preprocessor.transform(df)
        probs = self.model.predict(X_proc, verbose=0).ravel()

        threshold = float(self.thresholds.get("decision_threshold", 0.5))
        summary = {"Low": 0, "Medium": 0, "High": 0}
        items = []

        for idx, prob_val in enumerate(probs):
            prob = round(float(prob_val), 4)
            risk = classify_risk(prob, self.thresholds)
            summary[risk] += 1
            items.append(
                {
                    "index": idx,
                    "probability": prob,
                    "predicted_label": "Yes" if prob >= threshold else "No",
                    "risk_category": risk,
                }
            )

        return {
            "total_records": len(items),
            "model_version": self.model_version,
            "summary": summary,
            "predictions": items,
        }


ml_service = MLService()
