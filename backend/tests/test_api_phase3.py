"""Automated tests for Phase 3: FastAPI health, prediction, and model endpoints."""

from fastapi.testclient import TestClient
from app.main import app

VALID_EMPLOYEE_PAYLOAD = {
    "DailyRate": 800,
    "DistanceFromHome": 10,
    "Education": 3,
    "EnvironmentSatisfaction": 2,
    "HourlyRate": 65,
    "JobInvolvement": 3,
    "JobLevel": 2,
    "JobSatisfaction": 2,
    "MonthlyIncome": 4500,
    "MonthlyRate": 14000,
    "NumCompaniesWorked": 3,
    "PercentSalaryHike": 12,
    "PerformanceRating": 3,
    "RelationshipSatisfaction": 3,
    "StockOptionLevel": 0,
    "TotalWorkingYears": 6,
    "TrainingTimesLastYear": 2,
    "WorkLifeBalance": 2,
    "YearsAtCompany": 3,
    "YearsInCurrentRole": 2,
    "YearsSinceLastPromotion": 1,
    "YearsWithCurrManager": 2,
    "BusinessTravel": "Travel_Frequently",
    "Department": "Sales",
    "EducationField": "Marketing",
    "JobRole": "Sales Executive",
    "OverTime": "Yes",
}


def test_health_endpoint():
    with TestClient(app) as client:
        res = client.get("/api/health")
        assert res.status_code == 200
        data = res.json()
        assert data["status"] == "ok"
        assert data["ml_model_loaded"] is True


def test_predict_single_valid():
    with TestClient(app) as client:
        res = client.post("/api/predict", json=VALID_EMPLOYEE_PAYLOAD)
        assert res.status_code == 200
        data = res.json()
        assert 0.0 <= data["probability"] <= 1.0
        assert data["predicted_label"] in ("Yes", "No")
        assert data["risk_category"] in ("Low", "Medium", "High")
        assert isinstance(data["top_factors"], list)
        assert "limitations" in data and "responsible_guidance" in data


def test_predict_invalid_input_returns_422():
    bad_payload = dict(VALID_EMPLOYEE_PAYLOAD)
    bad_payload["JobSatisfaction"] = 99  # Out of 1-4 range
    bad_payload["OverTime"] = "InvalidValue"
    with TestClient(app) as client:
        res = client.post("/api/predict", json=bad_payload)
        assert res.status_code == 422


def test_predict_batch_valid():
    with TestClient(app) as client:
        res = client.post(
            "/api/predict/batch",
            json={"records": [VALID_EMPLOYEE_PAYLOAD, VALID_EMPLOYEE_PAYLOAD]},
        )
        assert res.status_code == 200
        data = res.json()
        assert data["total_records"] == 2
        assert len(data["predictions"]) == 2


def test_model_metrics_and_importance():
    with TestClient(app) as client:
        m_res = client.get("/api/model/metrics")
        assert m_res.status_code == 200
        assert "ann" in m_res.json()
        assert "logistic_regression" in m_res.json()

        i_res = client.get("/api/model/importance")
        assert i_res.status_code == 200
        assert len(i_res.json()["global_importance"]) == 27
