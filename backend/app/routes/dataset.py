"""Secure CSV upload, schema validation, and batch prediction endpoint."""

import io
import json
import math
from typing import Any, Dict
import pandas as pd
from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status
from sqlalchemy.orm import Session

from app.config import settings
from app.database.models import DatasetMetadata
from app.database.session import get_db
from app.services.ml_service import ml_service
from ml.schema import MODEL_FEATURES, validate_dataset_schema

router = APIRouter(prefix="/dataset", tags=["Dataset"])


def _clean_for_json(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    cleaned = []
    for row in records:
        cleaned.append(
            {
                k: (None if isinstance(v, float) and math.isnan(v) else v)
                for k, v in row.items()
            }
        )
    return cleaned


@router.post("/upload")
async def upload_csv_dataset(
    file: UploadFile = File(...),
    predict: bool = Query(False, description="Run batch ANN predictions if schema is valid"),
    db: Session = Depends(get_db),
):
    """Validate an uploaded CSV against the supported schema and optionally run batch predictions."""
    filename = file.filename or "upload.csv"
    if not filename.lower().endswith(".csv"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only .csv files are supported.",
        )

    raw_bytes = await file.read()
    max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    if len(raw_bytes) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded CSV file is empty.",
        )
    if len(raw_bytes) > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds maximum allowed size of {settings.MAX_UPLOAD_SIZE_MB} MB.",
        )

    try:
        df = pd.read_csv(io.BytesIO(raw_bytes))
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unable to parse CSV file: {exc}",
        ) from exc

    if len(df) > 5000:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Dataset exceeds the 5,000-row safety limit for interactive upload.",
        )

    report = validate_dataset_schema(df, require_target=False)

    meta = DatasetMetadata(
        filename=filename,
        row_count=report["row_count"],
        valid_row_count=report["row_count"] if report["is_valid"] else 0,
        missing_values_json=json.dumps(report["missing_values"]),
        invalid_columns_json=json.dumps(report["unexpected_columns"]),
    )
    db.add(meta)
    db.commit()

    preview = _clean_for_json(df.head(10).to_dict(orient="records"))
    response: Dict[str, Any] = {
        "filename": filename,
        "validation": report,
        "preview": preview,
        "batch_predictions": None,
    }

    if predict:
        if not report["is_valid"]:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Cannot run predictions; missing required columns: {report['missing_required_columns']}",
            )
        try:
            records = df[MODEL_FEATURES].to_dict(orient="records")
            response["batch_predictions"] = ml_service.predict_batch(records)
        except RuntimeError as exc:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)
            ) from exc

    return response
