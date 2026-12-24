"""Database initialization and initial dataset/model metadata seeding."""

import json
import pandas as pd
from sqlalchemy.orm import Session

from app.config import BACKEND_DIR, logger
from app.database.models import Employee, ModelMetadata
from app.database.session import Base, SessionLocal, engine
from app.services.ml_service import ml_service
from ml.evaluation.explain import classify_risk
from ml.schema import MODEL_FEATURES, TARGET_COLUMN

DEFAULT_CSV_PATH = BACKEND_DIR / "data" / "WA_Fn-UseC_-HR-Employee-Attrition.csv"


def seed_database(db: Session) -> None:
    """Seed employees from IBM HR CSV (without PII) and model metadata if tables are empty."""
    if db.query(Employee).count() == 0 and DEFAULT_CSV_PATH.exists():
        df = pd.read_csv(DEFAULT_CSV_PATH).drop_duplicates().copy()
        probs = None
        if ml_service.loaded and ml_service.model is not None and ml_service.preprocessor is not None:
            X_proc = ml_service.preprocessor.transform(df[MODEL_FEATURES])
            probs = ml_service.model.predict(X_proc, verbose=0).ravel()

        employees_to_insert = []
        for idx, row in df.reset_index(drop=True).iterrows():
            record = {feat: row[feat] for feat in MODEL_FEATURES}
            prob_val = round(float(probs[idx]), 4) if probs is not None else None
            risk_val = (
                classify_risk(prob_val, ml_service.thresholds)
                if prob_val is not None
                else None
            )
            employees_to_insert.append(
                Employee(
                    **record,
                    attrition_actual=str(row[TARGET_COLUMN]) if TARGET_COLUMN in df.columns else None,
                    latest_probability=prob_val,
                    latest_risk_category=risk_val,
                )
            )

        db.bulk_save_objects(employees_to_insert)
        db.commit()
        logger.info("Seeded %d employee records into SQLite.", len(employees_to_insert))

    if db.query(ModelMetadata).count() == 0 and ml_service.metrics:
        ann = ml_service.metrics.get("ann", {})
        lr = ml_service.metrics.get("logistic_regression", {})
        thresholds_str = json.dumps(ml_service.thresholds)
        payload_str = json.dumps(ml_service.metrics)

        if ann:
            db.add(
                ModelMetadata(
                    model_version=ml_service.model_version,
                    algorithm="ANN (Keras)",
                    accuracy=float(ann.get("accuracy", 0.0)),
                    precision=float(ann.get("precision", 0.0)),
                    recall=float(ann.get("recall", 0.0)),
                    f1_score=float(ann.get("f1_score", 0.0)),
                    roc_auc=float(ann.get("roc_auc", 0.0)),
                    thresholds_json=thresholds_str,
                    metrics_payload_json=payload_str,
                )
            )
        if lr:
            db.add(
                ModelMetadata(
                    model_version=ml_service.model_version,
                    algorithm="LogisticRegression",
                    accuracy=float(lr.get("accuracy", 0.0)),
                    precision=float(lr.get("precision", 0.0)),
                    recall=float(lr.get("recall", 0.0)),
                    f1_score=float(lr.get("f1_score", 0.0)),
                    roc_auc=float(lr.get("roc_auc", 0.0)),
                    thresholds_json=thresholds_str,
                    metrics_payload_json=payload_str,
                )
            )
        db.commit()
        logger.info("Seeded ModelMetadata records into SQLite.")


def init_db_and_seed() -> None:
    """Create all database tables and seed initial data if empty."""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
