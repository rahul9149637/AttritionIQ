"""Automated tests for Phase 7: CSV upload validation, batch prediction, and CSV/PDF reports."""

import io
from fastapi.testclient import TestClient
from app.main import app
from tests.test_api_phase3 import VALID_EMPLOYEE_PAYLOAD


def _make_csv_bytes(rows: list[dict]) -> bytes:
    headers = list(rows[0].keys())
    lines = [",".join(headers)]
    for r in rows:
        lines.append(",".join(str(r[h]) for h in headers))
    return "\n".join(lines).encode("utf-8")


def test_csv_upload_valid_and_batch_predict():
    csv_bytes = _make_csv_bytes([VALID_EMPLOYEE_PAYLOAD, VALID_EMPLOYEE_PAYLOAD])
    with TestClient(app) as client:
        res = client.post(
            "/api/dataset/upload?predict=true",
            files={"file": ("sample.csv", io.BytesIO(csv_bytes), "text/csv")},
        )
        assert res.status_code == 200
        data = res.json()
        assert data["validation"]["is_valid"] is True
        assert data["batch_predictions"]["total_records"] == 2


def test_csv_upload_invalid_extension():
    with TestClient(app) as client:
        res = client.post(
            "/api/dataset/upload",
            files={"file": ("bad.txt", io.BytesIO(b"hello"), "text/plain")},
        )
        assert res.status_code == 400


def test_csv_upload_missing_columns():
    bad_row = dict(VALID_EMPLOYEE_PAYLOAD)
    del bad_row["MonthlyIncome"]
    csv_bytes = _make_csv_bytes([bad_row])
    with TestClient(app) as client:
        res = client.post(
            "/api/dataset/upload?predict=false",
            files={"file": ("missing.csv", io.BytesIO(csv_bytes), "text/csv")},
        )
        assert res.status_code == 200
        assert res.json()["validation"]["is_valid"] is False
        assert "MonthlyIncome" in res.json()["validation"]["missing_required_columns"]


def test_reports_export_csv_and_pdf():
    with TestClient(app) as client:
        csv_res = client.get("/api/reports/export?format=csv&report_type=predictions")
        assert csv_res.status_code == 200
        assert "text/csv" in csv_res.headers["content-type"]
        assert "EstimatedProbability" in csv_res.text

        pdf_res = client.get("/api/reports/export?format=pdf&report_type=analytics")
        assert pdf_res.status_code == 200
        assert "application/pdf" in pdf_res.headers["content-type"]
        assert pdf_res.content.startswith(b"%PDF-")
