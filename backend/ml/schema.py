"""Validated dataset schema and preprocessing column definitions for AttritionIQ."""

from typing import Any, Dict, List
import pandas as pd

TARGET_COLUMN = "Attrition"

# Identifiers and constant columns excluded from model training and inference
IDENTIFIER_AND_CONSTANT_COLUMNS: List[str] = [
    "EmployeeNumber",
    "EmployeeCount",
    "Over18",
    "StandardHours",
]

# Sensitive demographic attributes excluded from prediction inputs
# Retained only for access-controlled fairness auditing
SENSITIVE_FEATURES: List[str] = [
    "Age",
    "Gender",
    "MaritalStatus",
]

NUMERIC_FEATURES: List[str] = [
    "DailyRate",
    "DistanceFromHome",
    "Education",
    "EnvironmentSatisfaction",
    "HourlyRate",
    "JobInvolvement",
    "JobLevel",
    "JobSatisfaction",
    "MonthlyIncome",
    "MonthlyRate",
    "NumCompaniesWorked",
    "PercentSalaryHike",
    "PerformanceRating",
    "RelationshipSatisfaction",
    "StockOptionLevel",
    "TotalWorkingYears",
    "TrainingTimesLastYear",
    "WorkLifeBalance",
    "YearsAtCompany",
    "YearsInCurrentRole",
    "YearsSinceLastPromotion",
    "YearsWithCurrManager",
]

CATEGORICAL_FEATURES: List[str] = [
    "BusinessTravel",
    "Department",
    "EducationField",
    "JobRole",
    "OverTime",
]

MODEL_FEATURES: List[str] = NUMERIC_FEATURES + CATEGORICAL_FEATURES

CATEGORICAL_VALUES: Dict[str, List[str]] = {
    "BusinessTravel": ["Non-Travel", "Travel_Rarely", "Travel_Frequently"],
    "Department": ["Human Resources", "Research & Development", "Sales"],
    "EducationField": [
        "Human Resources",
        "Life Sciences",
        "Marketing",
        "Medical",
        "Other",
        "Technical Degree",
    ],
    "JobRole": [
        "Healthcare Representative",
        "Human Resources",
        "Laboratory Technician",
        "Manager",
        "Manufacturing Director",
        "Research Director",
        "Research Scientist",
        "Sales Executive",
        "Sales Representative",
    ],
    "OverTime": ["No", "Yes"],
}


def validate_dataset_schema(
    df: pd.DataFrame, require_target: bool = True
) -> Dict[str, Any]:
    """
    Inspect a DataFrame against the supported AttritionIQ feature schema.

    Returns a structured report with missing required columns, unexpected columns,
    duplicate row count, constant columns, and per-column missing-value counts.
    """
    required_cols = list(MODEL_FEATURES)
    if require_target:
        required_cols.append(TARGET_COLUMN)

    actual_cols = list(df.columns)
    missing_required = [col for col in required_cols if col not in actual_cols]

    known_cols = set(
        MODEL_FEATURES
        + [TARGET_COLUMN]
        + IDENTIFIER_AND_CONSTANT_COLUMNS
        + SENSITIVE_FEATURES
    )
    unexpected_columns = [col for col in actual_cols if col not in known_cols]

    constant_columns = [
        col for col in actual_cols if df[col].nunique(dropna=True) <= 1
    ]
    missing_values = {
        col: int(df[col].isna().sum())
        for col in actual_cols
        if int(df[col].isna().sum()) > 0
    }
    duplicate_rows = int(df.duplicated().sum())

    is_valid = len(missing_required) == 0 and len(df) > 0

    return {
        "is_valid": is_valid,
        "row_count": int(len(df)),
        "column_count": int(len(actual_cols)),
        "missing_required_columns": missing_required,
        "unexpected_columns": unexpected_columns,
        "constant_columns": constant_columns,
        "missing_values": missing_values,
        "duplicate_rows": duplicate_rows,
        "supported_features": MODEL_FEATURES,
    }
