"""Health check endpoint."""

from fastapi import APIRouter
from app.config import settings
from app.services.ml_service import ml_service

router = APIRouter(tags=["Health"])


@router.get("/health")
def health_check():
    """Return service health and ML artifact readiness."""
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "environment": settings.APP_ENV,
        "ml_model_loaded": ml_service.loaded,
        "model_version": ml_service.model_version,
    }
