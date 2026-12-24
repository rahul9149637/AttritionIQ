"""Analytics endpoints computed directly from SQLite Employee & PredictionHistory tables."""

from collections import defaultdict
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.models import Employee, PredictionHistory
from app.database.session import get_db
from app.services.ml_service import ml_service

router = APIRouter(prefix="/analytics", tags=["Analytics"])

SATISFACTION_LABELS = {1: "Low (1)", 2: "Medium (2)", 3: "High (3)", 4: "Very High (4)"}
WLB_LABELS = {1: "Bad (1)", 2: "Good (2)", 3: "Better (3)", 4: "Best (4)"}


def _rate(count_yes: int, total: int) -> float:
    return round((count_yes / total) * 100, 2) if total > 0 else 0.0


def _build_analytics_payload(
    employees: List[Employee], recent_preds: List[PredictionHistory]
) -> Dict[str, Any]:
    total_employees = len(employees)

    hist_rows = [e for e in employees if e.attrition_actual in ("Yes", "No")]
    hist_yes = sum(1 for e in hist_rows if e.attrition_actual == "Yes")
    actual_attrition_rate = _rate(hist_yes, len(hist_rows))

    risk_groups = {"Low": 0, "Medium": 0, "High": 0}
    for e in employees:
        if e.latest_risk_category in risk_groups:
            risk_groups[e.latest_risk_category] += 1

    # Department breakdown
    dept_map: Dict[str, Dict[str, int]] = defaultdict(
        lambda: {"total": 0, "hist_total": 0, "attrition_count": 0, "high_risk_count": 0}
    )
    role_map: Dict[str, Dict[str, int]] = defaultdict(
        lambda: {"count": 0, "hist_total": 0, "attrition_count": 0}
    )
    sat_map: Dict[int, Dict[str, int]] = defaultdict(
        lambda: {"count": 0, "hist_total": 0, "attrition_count": 0}
    )
    ot_map: Dict[str, Dict[str, int]] = defaultdict(
        lambda: {"count": 0, "hist_total": 0, "attrition_count": 0}
    )
    wlb_map: Dict[int, Dict[str, int]] = defaultdict(
        lambda: {"count": 0, "hist_total": 0, "attrition_count": 0}
    )
    income_buckets = {
        "< 3k": {"count": 0, "hist_total": 0, "attrition_count": 0},
        "3k - 6k": {"count": 0, "hist_total": 0, "attrition_count": 0},
        "6k - 10k": {"count": 0, "hist_total": 0, "attrition_count": 0},
        "10k+": {"count": 0, "hist_total": 0, "attrition_count": 0},
    }
    tenure_buckets = {
        "0-2 yrs": {"count": 0, "hist_total": 0, "attrition_count": 0},
        "3-5 yrs": {"count": 0, "hist_total": 0, "attrition_count": 0},
        "6-10 yrs": {"count": 0, "hist_total": 0, "attrition_count": 0},
        "10+ yrs": {"count": 0, "hist_total": 0, "attrition_count": 0},
    }

    for e in employees:
        is_hist = e.attrition_actual in ("Yes", "No")
        is_yes = 1 if e.attrition_actual == "Yes" else 0

        d = dept_map[e.Department]
        d["total"] += 1
        d["hist_total"] += 1 if is_hist else 0
        d["attrition_count"] += is_yes
        if e.latest_risk_category == "High":
            d["high_risk_count"] += 1

        r = role_map[e.JobRole]
        r["count"] += 1
        r["hist_total"] += 1 if is_hist else 0
        r["attrition_count"] += is_yes

        s = sat_map[e.JobSatisfaction]
        s["count"] += 1
        s["hist_total"] += 1 if is_hist else 0
        s["attrition_count"] += is_yes

        o = ot_map[e.OverTime]
        o["count"] += 1
        o["hist_total"] += 1 if is_hist else 0
        o["attrition_count"] += is_yes

        w = wlb_map[e.WorkLifeBalance]
        w["count"] += 1
        w["hist_total"] += 1 if is_hist else 0
        w["attrition_count"] += is_yes

        if e.MonthlyIncome < 3000:
            ib = income_buckets["< 3k"]
        elif e.MonthlyIncome < 6000:
            ib = income_buckets["3k - 6k"]
        elif e.MonthlyIncome < 10000:
            ib = income_buckets["6k - 10k"]
        else:
            ib = income_buckets["10k+"]
        ib["count"] += 1
        ib["hist_total"] += 1 if is_hist else 0
        ib["attrition_count"] += is_yes

        if e.YearsAtCompany <= 2:
            tb = tenure_buckets["0-2 yrs"]
        elif e.YearsAtCompany <= 5:
            tb = tenure_buckets["3-5 yrs"]
        elif e.YearsAtCompany <= 10:
            tb = tenure_buckets["6-10 yrs"]
        else:
            tb = tenure_buckets["10+ yrs"]
        tb["count"] += 1
        tb["hist_total"] += 1 if is_hist else 0
        tb["attrition_count"] += is_yes

    department_attrition = [
        {
            "department": dept,
            "total": vals["total"],
            "attrition_count": vals["attrition_count"],
            "attrition_rate": _rate(vals["attrition_count"], vals["hist_total"]),
            "high_risk_count": vals["high_risk_count"],
        }
        for dept, vals in sorted(dept_map.items())
    ]

    job_role_distribution = [
        {
            "job_role": role,
            "count": vals["count"],
            "attrition_count": vals["attrition_count"],
            "attrition_rate": _rate(vals["attrition_count"], vals["hist_total"]),
        }
        for role, vals in sorted(role_map.items(), key=lambda x: x[1]["count"], reverse=True)
    ]

    job_satisfaction_analysis = [
        {
            "level": lvl,
            "label": SATISFACTION_LABELS.get(lvl, str(lvl)),
            "count": vals["count"],
            "attrition_rate": _rate(vals["attrition_count"], vals["hist_total"]),
        }
        for lvl, vals in sorted(sat_map.items())
    ]

    overtime_analysis = [
        {
            "overtime": ot,
            "count": vals["count"],
            "attrition_count": vals["attrition_count"],
            "attrition_rate": _rate(vals["attrition_count"], vals["hist_total"]),
        }
        for ot, vals in sorted(ot_map.items())
    ]

    work_life_balance_analysis = [
        {
            "level": lvl,
            "label": WLB_LABELS.get(lvl, str(lvl)),
            "count": vals["count"],
            "attrition_rate": _rate(vals["attrition_count"], vals["hist_total"]),
        }
        for lvl, vals in sorted(wlb_map.items())
    ]

    income_distribution = [
        {
            "bucket": k,
            "count": v["count"],
            "attrition_rate": _rate(v["attrition_count"], v["hist_total"]),
        }
        for k, v in income_buckets.items()
    ]

    years_at_company_distribution = [
        {
            "bucket": k,
            "count": v["count"],
            "attrition_rate": _rate(v["attrition_count"], v["hist_total"]),
        }
        for k, v in tenure_buckets.items()
    ]

    recent_activity = [
        {
            "id": p.id,
            "employee_id": p.employee_id,
            "department": p.department,
            "job_role": p.job_role,
            "probability": p.probability,
            "predicted_label": p.predicted_label,
            "risk_category": p.risk_category,
            "model_version": p.model_version,
            "created_at": p.created_at.isoformat() if p.created_at else None,
        }
        for p in recent_preds
    ]

    ann_metrics = ml_service.metrics.get("ann", {})
    return {
        "total_employees": total_employees,
        "historical_records_count": len(hist_rows),
        "actual_attrition_rate": actual_attrition_rate,
        "risk_groups": risk_groups,
        "department_attrition": department_attrition,
        "job_role_distribution": job_role_distribution,
        "job_satisfaction_analysis": job_satisfaction_analysis,
        "overtime_analysis": overtime_analysis,
        "work_life_balance_analysis": work_life_balance_analysis,
        "income_distribution": income_distribution,
        "years_at_company_distribution": years_at_company_distribution,
        "recent_predictions": recent_activity,
        "model_summary": {
            "model_version": ml_service.model_version,
            "loaded": ml_service.loaded,
            "roc_auc": ann_metrics.get("roc_auc"),
            "f1_score": ann_metrics.get("f1_score"),
            "accuracy": ann_metrics.get("accuracy"),
        },
    }


@router.get("/overview")
def get_analytics_overview(db: Session = Depends(get_db)):
    """Return executive dashboard KPIs, distributions, and recent prediction activity."""
    employees = db.query(Employee).all()
    recent_preds = (
        db.query(PredictionHistory)
        .order_by(PredictionHistory.created_at.desc())
        .limit(8)
        .all()
    )
    return _build_analytics_payload(employees, recent_preds)


@router.get("/departments")
def get_filtered_analytics(
    department: Optional[str] = Query(None),
    job_role: Optional[str] = Query(None),
    over_time: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    """Return filtered analytics across department, job role, and overtime dimensions."""
    query = db.query(Employee)
    if department:
        query = query.filter(Employee.Department == department)
    if job_role:
        query = query.filter(Employee.JobRole == job_role)
    if over_time:
        query = query.filter(Employee.OverTime == over_time)
    employees = query.all()
    return _build_analytics_payload(employees, [])
