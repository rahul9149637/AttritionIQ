"""Pydantic schemas for Employee CRUD and Prediction History."""

from datetime import datetime
from typing import Any, List, Literal, Optional
from pydantic import BaseModel, ConfigDict, Field

from app.schemas.prediction import EmployeePredictionInput


class EmployeeCreate(EmployeePredictionInput):
    """Schema for creating a new employee record."""

    attrition_actual: Optional[Literal["Yes", "No"]] = None


class EmployeeUpdate(BaseModel):
    """Schema for updating an existing employee record (partial updates supported)."""

    DailyRate: Optional[float] = Field(None, ge=100, le=2000)
    DistanceFromHome: Optional[int] = Field(None, ge=1, le=50)
    Education: Optional[int] = Field(None, ge=1, le=5)
    EnvironmentSatisfaction: Optional[int] = Field(None, ge=1, le=4)
    HourlyRate: Optional[float] = Field(None, ge=20, le=150)
    JobInvolvement: Optional[int] = Field(None, ge=1, le=4)
    JobLevel: Optional[int] = Field(None, ge=1, le=5)
    JobSatisfaction: Optional[int] = Field(None, ge=1, le=4)
    MonthlyIncome: Optional[float] = Field(None, ge=500, le=30000)
    MonthlyRate: Optional[float] = Field(None, ge=1000, le=35000)
    NumCompaniesWorked: Optional[int] = Field(None, ge=0, le=20)
    PercentSalaryHike: Optional[int] = Field(None, ge=0, le=50)
    PerformanceRating: Optional[int] = Field(None, ge=1, le=4)
    RelationshipSatisfaction: Optional[int] = Field(None, ge=1, le=4)
    StockOptionLevel: Optional[int] = Field(None, ge=0, le=3)
    TotalWorkingYears: Optional[int] = Field(None, ge=0, le=50)
    TrainingTimesLastYear: Optional[int] = Field(None, ge=0, le=10)
    WorkLifeBalance: Optional[int] = Field(None, ge=1, le=4)
    YearsAtCompany: Optional[int] = Field(None, ge=0, le=50)
    YearsInCurrentRole: Optional[int] = Field(None, ge=0, le=40)
    YearsSinceLastPromotion: Optional[int] = Field(None, ge=0, le=30)
    YearsWithCurrManager: Optional[int] = Field(None, ge=0, le=40)
    BusinessTravel: Optional[Literal["Non-Travel", "Travel_Rarely", "Travel_Frequently"]] = None
    Department: Optional[Literal["Human Resources", "Research & Development", "Sales"]] = None
    EducationField: Optional[
        Literal[
            "Human Resources",
            "Life Sciences",
            "Marketing",
            "Medical",
            "Other",
            "Technical Degree",
        ]
    ] = None
    JobRole: Optional[
        Literal[
            "Healthcare Representative",
            "Human Resources",
            "Laboratory Technician",
            "Manager",
            "Manufacturing Director",
            "Research Director",
            "Research Scientist",
            "Sales Executive",
            "Sales Representative",
        ]
    ] = None
    OverTime: Optional[Literal["No", "Yes"]] = None
    attrition_actual: Optional[Literal["Yes", "No"]] = None


class EmployeeOut(EmployeePredictionInput):
    model_config = ConfigDict(from_attributes=True)

    id: int
    attrition_actual: Optional[str] = None
    latest_probability: Optional[float] = None
    latest_risk_category: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class PredictionHistoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    employee_id: Optional[int] = None
    department: Optional[str] = None
    job_role: Optional[str] = None
    probability: float
    predicted_label: str
    risk_category: str
    model_version: str
    top_factors: List[Any] = []
    created_at: datetime


class EmployeeListResponse(BaseModel):
    items: List[EmployeeOut]
    total: int
    page: int
    page_size: int
    total_pages: int


class EmployeeDetailResponse(BaseModel):
    employee: EmployeeOut
    prediction_history: List[PredictionHistoryOut]
