"""Pydantic schemas for single/batch prediction and model metadata endpoints."""

from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field


class EmployeePredictionInput(BaseModel):
    """Validated input schema matching the 27 model features (no PII/sensitive fields)."""

    DailyRate: float = Field(..., ge=100, le=2000, description="Daily rate")
    DistanceFromHome: int = Field(..., ge=1, le=50, description="Distance from home (km/miles)")
    Education: int = Field(..., ge=1, le=5, description="Education level (1-5)")
    EnvironmentSatisfaction: int = Field(..., ge=1, le=4, description="Environment satisfaction (1-4)")
    HourlyRate: float = Field(..., ge=20, le=150, description="Hourly rate")
    JobInvolvement: int = Field(..., ge=1, le=4, description="Job involvement (1-4)")
    JobLevel: int = Field(..., ge=1, le=5, description="Job level (1-5)")
    JobSatisfaction: int = Field(..., ge=1, le=4, description="Job satisfaction (1-4)")
    MonthlyIncome: float = Field(..., ge=500, le=30000, description="Monthly income")
    MonthlyRate: float = Field(..., ge=1000, le=35000, description="Monthly rate")
    NumCompaniesWorked: int = Field(..., ge=0, le=20, description="Number of prior companies")
    PercentSalaryHike: int = Field(..., ge=0, le=50, description="Last salary hike percentage")
    PerformanceRating: int = Field(..., ge=1, le=4, description="Performance rating (1-4)")
    RelationshipSatisfaction: int = Field(..., ge=1, le=4, description="Relationship satisfaction (1-4)")
    StockOptionLevel: int = Field(..., ge=0, le=3, description="Stock option level (0-3)")
    TotalWorkingYears: int = Field(..., ge=0, le=50, description="Total working years")
    TrainingTimesLastYear: int = Field(..., ge=0, le=10, description="Trainings attended last year")
    WorkLifeBalance: int = Field(..., ge=1, le=4, description="Work-life balance (1-4)")
    YearsAtCompany: int = Field(..., ge=0, le=50, description="Years at company")
    YearsInCurrentRole: int = Field(..., ge=0, le=40, description="Years in current role")
    YearsSinceLastPromotion: int = Field(..., ge=0, le=30, description="Years since last promotion")
    YearsWithCurrManager: int = Field(..., ge=0, le=40, description="Years with current manager")

    BusinessTravel: Literal["Non-Travel", "Travel_Rarely", "Travel_Frequently"]
    Department: Literal["Human Resources", "Research & Development", "Sales"]
    EducationField: Literal[
        "Human Resources",
        "Life Sciences",
        "Marketing",
        "Medical",
        "Other",
        "Technical Degree",
    ]
    JobRole: Literal[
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
    OverTime: Literal["No", "Yes"]


class FeatureContribution(BaseModel):
    feature: str
    value: Any
    contribution: float
    direction: Literal["increases_risk", "decreases_risk"]


class PredictionResponse(BaseModel):
    probability: float
    predicted_label: Literal["Yes", "No"]
    risk_category: Literal["Low", "Medium", "High"]
    decision_threshold: float
    model_version: str
    top_factors: List[FeatureContribution]
    limitations: str
    responsible_guidance: str


class BatchPredictionRequest(BaseModel):
    records: List[EmployeePredictionInput] = Field(..., min_length=1, max_length=1000)


class BatchPredictionItem(BaseModel):
    index: int
    probability: float
    predicted_label: Literal["Yes", "No"]
    risk_category: Literal["Low", "Medium", "High"]


class BatchPredictionResponse(BaseModel):
    total_records: int
    model_version: str
    summary: Dict[str, int]
    predictions: List[BatchPredictionItem]
