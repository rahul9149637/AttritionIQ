"""Employee CRUD endpoints backed by SQLite via SQLAlchemy."""

import json
import math
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.database.models import Employee, PredictionHistory
from app.database.session import get_db
from app.schemas.employee import (
    EmployeeCreate,
    EmployeeDetailResponse,
    EmployeeListResponse,
    EmployeeOut,
    EmployeeUpdate,
    PredictionHistoryOut,
)
from app.services.ml_service import ml_service
from ml.schema import MODEL_FEATURES

router = APIRouter(prefix="/employees", tags=["Employees"])


def _run_employee_prediction(employee: Employee, db: Session) -> None:
    """Estimate risk for an employee record if ML artifacts are loaded."""
    if not ml_service.loaded:
        return
    feature_payload = {feat: getattr(employee, feat) for feat in MODEL_FEATURES}
    result = ml_service.predict_single(feature_payload)
    employee.latest_probability = result["probability"]
    employee.latest_risk_category = result["risk_category"]
    db.add(
        PredictionHistory(
            employee_id=employee.id,
            department=employee.Department,
            job_role=employee.JobRole,
            probability=result["probability"],
            predicted_label=result["predicted_label"],
            risk_category=result["risk_category"],
            model_version=result["model_version"],
            top_factors_json=json.dumps(result["top_factors"]),
        )
    )


@router.get("", response_model=EmployeeListResponse)
def list_employees(
    search: Optional[str] = Query(None, description="Search by job role, department, education field, or ID"),
    department: Optional[str] = Query(None, description="Filter by department"),
    risk_category: Optional[str] = Query(None, description="Filter by Low, Medium, or High risk"),
    page: int = Query(1, ge=1),
    page_size: int = Query(15, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """Return a paginated, searchable, and filterable list of employees."""
    query = db.query(Employee)

    if department:
        query = query.filter(Employee.Department == department)
    if risk_category:
        query = query.filter(Employee.latest_risk_category == risk_category)
    if search:
        term = search.strip()
        filters = [
            Employee.JobRole.ilike(f"%{term}%"),
            Employee.Department.ilike(f"%{term}%"),
            Employee.EducationField.ilike(f"%{term}%"),
        ]
        if term.isdigit():
            filters.append(Employee.id == int(term))
        query = query.filter(or_(*filters))

    total = query.count()
    total_pages = max(1, math.ceil(total / page_size))
    items = (
        query.order_by(Employee.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages,
    }


@router.post("", response_model=EmployeeOut, status_code=status.HTTP_201_CREATED)
def create_employee(payload: EmployeeCreate, db: Session = Depends(get_db)):
    """Create a new employee record and compute initial risk estimate."""
    employee = Employee(**payload.model_dump())
    db.add(employee)
    db.flush()
    _run_employee_prediction(employee, db)
    db.commit()
    db.refresh(employee)
    return employee


@router.get("/{employee_id}", response_model=EmployeeDetailResponse)
def get_employee(employee_id: int, db: Session = Depends(get_db)):
    """Fetch an employee record and their prediction history."""
    employee = db.query(Employee).filter(Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found"
        )
    history_rows = (
        db.query(PredictionHistory)
        .filter(PredictionHistory.employee_id == employee_id)
        .order_by(PredictionHistory.created_at.desc())
        .limit(20)
        .all()
    )
    history_out = [
        PredictionHistoryOut(
            id=row.id,
            employee_id=row.employee_id,
            department=row.department,
            job_role=row.job_role,
            probability=row.probability,
            predicted_label=row.predicted_label,
            risk_category=row.risk_category,
            model_version=row.model_version,
            top_factors=json.loads(row.top_factors_json or "[]"),
            created_at=row.created_at,
        )
        for row in history_rows
    ]
    return {"employee": employee, "prediction_history": history_out}


@router.put("/{employee_id}", response_model=EmployeeOut)
def update_employee(
    employee_id: int, payload: EmployeeUpdate, db: Session = Depends(get_db)
):
    """Update an existing employee record and refresh its risk estimate."""
    employee = db.query(Employee).filter(Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found"
        )
    updates = payload.model_dump(exclude_unset=True)
    for field, val in updates.items():
        setattr(employee, field, val)

    _run_employee_prediction(employee, db)
    db.commit()
    db.refresh(employee)
    return employee


@router.delete("/{employee_id}", status_code=status.HTTP_200_OK)
def delete_employee(employee_id: int, db: Session = Depends(get_db)):
    """Delete an employee record from SQLite."""
    employee = db.query(Employee).filter(Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found"
        )
    db.delete(employee)
    db.commit()
    return {"deleted": True, "id": employee_id}
