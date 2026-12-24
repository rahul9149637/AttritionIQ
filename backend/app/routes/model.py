"""Model evaluation metrics and explainability endpoints."""

from fastapi import APIRouter, HTTPException, status
from app.services.ml_service import ml_service

router = APIRouter(prefix="/model", tags=["Model"])


@router.get("/metrics")
def get_model_metrics():
    """Return ANN vs Logistic Regression evaluation metrics, ROC, and training history."""
    try:
        ml_service.ensure_loaded()
    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)
        ) from exc
    return ml_service.metrics


@router.get("/importance")
def get_model_importance():
    """Return global feature importance scores from the saved evaluation artifacts."""
    try:
        ml_service.ensure_loaded()
    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)
        ) from exc
    return ml_service.importance
