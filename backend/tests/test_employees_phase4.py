"""Automated tests for Phase 4: SQLite database & Employee CRUD endpoints."""

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database.models import PredictionHistory
from app.database.session import Base, get_db
from app.main import app
from tests.test_api_phase3 import VALID_EMPLOYEE_PAYLOAD

TEST_DB_URL = "sqlite:///./test_attritioniq_phase4.db"
test_engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


def setup_module(_module):
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)
    app.dependency_overrides[get_db] = override_get_db


def teardown_module(_module):
    app.dependency_overrides.clear()
    test_engine.dispose()
    import os

    if os.path.exists("test_attritioniq_phase4.db"):
        os.remove("test_attritioniq_phase4.db")


def test_employee_crud_lifecycle():
    with TestClient(app) as client:
        # 1. Create employee
        create_res = client.post("/api/employees", json=VALID_EMPLOYEE_PAYLOAD)
        assert create_res.status_code == 201
        created = create_res.json()
        emp_id = created["id"]
        assert created["Department"] == "Sales"
        assert created["latest_risk_category"] in ("Low", "Medium", "High")

        # 2. List & filter
        list_res = client.get("/api/employees?department=Sales&search=Executive&page=1&page_size=10")
        assert list_res.status_code == 200
        list_data = list_res.json()
        assert list_data["total"] >= 1
        assert any(item["id"] == emp_id for item in list_data["items"])

        # 3. Get detail + prediction history
        detail_res = client.get(f"/api/employees/{emp_id}")
        assert detail_res.status_code == 200
        detail_data = detail_res.json()
        assert detail_data["employee"]["id"] == emp_id
        assert len(detail_data["prediction_history"]) >= 1

        # 4. Update employee
        update_res = client.put(
            f"/api/employees/{emp_id}",
            json={"MonthlyIncome": 12000, "OverTime": "No"},
        )
        assert update_res.status_code == 200
        assert update_res.json()["MonthlyIncome"] == 12000
        assert update_res.json()["OverTime"] == "No"

        # 5. Delete employee
        del_res = client.delete(f"/api/employees/{emp_id}")
        assert del_res.status_code == 200
        assert del_res.json()["deleted"] is True

        # 6. Verify 404 after delete
        not_found = client.get(f"/api/employees/{emp_id}")
        assert not_found.status_code == 404


def test_predict_persists_history():
    with TestClient(app) as client:
        res = client.post("/api/predict", json=VALID_EMPLOYEE_PAYLOAD)
        assert res.status_code == 200

    db = TestingSessionLocal()
    try:
        count = db.query(PredictionHistory).count()
        assert count >= 1
    finally:
        db.close()
