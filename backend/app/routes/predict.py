"""Single and batch attrition prediction endpoints (persisting history to SQLite)."""

import json
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database.models import Employee, PredictionHistory
from app.database.session import get_db
from app.schemas.prediction import (
    BatchPredictionRequest,
    BatchPredictionResponse,
    EmployeePredictionInput,
    PredictionResponse,
)
from app.services.ml_service import ml_service

router = APIRouter(tags=["Prediction"])


@router.post("/predict", response_model=PredictionResponse)
def predict_employee(
    payload: EmployeePredictionInput,
    employee_id: Optional[int] = Query(None, description="Optional employee ID to link prediction"),
    db: Session = Depends(get_db),
):
    """Estimate attrition probability, explain contributing features, and log to PredictionHistory."""
    try:
        result = ml_service.predict_single(payload.model_dump())
    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)
        ) from exc

    if employee_id is not None:
        emp = db.query(Employee).filter(Employee.id == employee_id).first()
        if emp:
            emp.latest_probability = result["probability"]
            emp.latest_risk_category = result["risk_category"]

    history_entry = PredictionHistory(
        employee_id=employee_id,
        department=payload.Department,
        job_role=payload.JobRole,
        probability=result["probability"],
        predicted_label=result["predicted_label"],
        risk_category=result["risk_category"],
        model_version=result["model_version"],
        top_factors_json=json.dumps(result["top_factors"]),
    )
    db.add(history_entry)
    db.commit()
    return result


@router.post("/predict/batch", response_model=BatchPredictionResponse)
def predict_batch(payload: BatchPredictionRequest):
    """Run batch attrition predictions on validated employee feature records."""
    try:
        records = [item.model_dump() for item in payload.records]
        return ml_service.predict_batch(records)
    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)
        ) from exc
