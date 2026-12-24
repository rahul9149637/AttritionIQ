"""SQLAlchemy ORM models for AttritionIQ (no unnecessary PII stored)."""

from datetime import datetime, timezone
from typing import Optional
from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class Employee(Base):
    __tablename__ = "employees"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    # Categorical model features
    BusinessTravel: Mapped[str] = mapped_column(String(50), nullable=False)
    Department: Mapped[str] = mapped_column(String(80), index=True, nullable=False)
    EducationField: Mapped[str] = mapped_column(String(80), nullable=False)
    JobRole: Mapped[str] = mapped_column(String(80), index=True, nullable=False)
    OverTime: Mapped[str] = mapped_column(String(10), nullable=False)

    # Numeric model features
    DailyRate: Mapped[float] = mapped_column(Float, nullable=False)
    DistanceFromHome: Mapped[int] = mapped_column(Integer, nullable=False)
    Education: Mapped[int] = mapped_column(Integer, nullable=False)
    EnvironmentSatisfaction: Mapped[int] = mapped_column(Integer, nullable=False)
    HourlyRate: Mapped[float] = mapped_column(Float, nullable=False)
    JobInvolvement: Mapped[int] = mapped_column(Integer, nullable=False)
    JobLevel: Mapped[int] = mapped_column(Integer, nullable=False)
    JobSatisfaction: Mapped[int] = mapped_column(Integer, nullable=False)
    MonthlyIncome: Mapped[float] = mapped_column(Float, nullable=False)
    MonthlyRate: Mapped[float] = mapped_column(Float, nullable=False)
    NumCompaniesWorked: Mapped[int] = mapped_column(Integer, nullable=False)
    PercentSalaryHike: Mapped[int] = mapped_column(Integer, nullable=False)
    PerformanceRating: Mapped[int] = mapped_column(Integer, nullable=False)
    RelationshipSatisfaction: Mapped[int] = mapped_column(Integer, nullable=False)
    StockOptionLevel: Mapped[int] = mapped_column(Integer, nullable=False)
    TotalWorkingYears: Mapped[int] = mapped_column(Integer, nullable=False)
    TrainingTimesLastYear: Mapped[int] = mapped_column(Integer, nullable=False)
    WorkLifeBalance: Mapped[int] = mapped_column(Integer, nullable=False)
    YearsAtCompany: Mapped[int] = mapped_column(Integer, nullable=False)
    YearsInCurrentRole: Mapped[int] = mapped_column(Integer, nullable=False)
    YearsSinceLastPromotion: Mapped[int] = mapped_column(Integer, nullable=False)
    YearsWithCurrManager: Mapped[int] = mapped_column(Integer, nullable=False)

    # Historical ground truth (nullable for newly added employees)
    attrition_actual: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)

    # Latest model-estimated risk snapshot
    latest_probability: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    latest_risk_category: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, onupdate=utc_now
    )

    predictions: Mapped[list["PredictionHistory"]] = relationship(
        "PredictionHistory", back_populates="employee", cascade="all, delete-orphan"
    )


class PredictionHistory(Base):
    __tablename__ = "prediction_history"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    employee_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("employees.id", ondelete="SET NULL"), nullable=True, index=True
    )
    department: Mapped[Optional[str]] = mapped_column(String(80), nullable=True)
    job_role: Mapped[Optional[str]] = mapped_column(String(80), nullable=True)
    probability: Mapped[float] = mapped_column(Float, nullable=False)
    predicted_label: Mapped[str] = mapped_column(String(10), nullable=False)
    risk_category: Mapped[str] = mapped_column(String(20), nullable=False)
    model_version: Mapped[str] = mapped_column(String(30), nullable=False)
    top_factors_json: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    employee: Mapped[Optional["Employee"]] = relationship(
        "Employee", back_populates="predictions"
    )


class DatasetMetadata(Base):
    __tablename__ = "dataset_metadata"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    row_count: Mapped[int] = mapped_column(Integer, nullable=False)
    valid_row_count: Mapped[int] = mapped_column(Integer, nullable=False)
    missing_values_json: Mapped[str] = mapped_column(Text, default="{}", nullable=False)
    invalid_columns_json: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
    uploaded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class ModelMetadata(Base):
    __tablename__ = "model_metadata"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    model_version: Mapped[str] = mapped_column(String(30), nullable=False)
    algorithm: Mapped[str] = mapped_column(String(80), nullable=False)
    accuracy: Mapped[float] = mapped_column(Float, nullable=False)
    precision: Mapped[float] = mapped_column(Float, nullable=False)
    recall: Mapped[float] = mapped_column(Float, nullable=False)
    f1_score: Mapped[float] = mapped_column(Float, nullable=False)
    roc_auc: Mapped[float] = mapped_column(Float, nullable=False)
    thresholds_json: Mapped[str] = mapped_column(Text, default="{}", nullable=False)
    metrics_payload_json: Mapped[str] = mapped_column(Text, default="{}", nullable=False)
    trained_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
