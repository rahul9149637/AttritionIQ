"""Downloadable CSV and PDF report generation endpoints."""

import csv
import io
from datetime import datetime, timezone
from typing import Literal
from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from sqlalchemy.orm import Session

from app.database.models import Employee
from app.database.session import get_db
from app.routes.analytics import _build_analytics_payload
from app.services.ml_service import LIMITATIONS_NOTICE, RESPONSIBLE_HR_GUIDANCE, ml_service

router = APIRouter(prefix="/reports", tags=["Reports"])


def _generate_csv_stream(report_type: str, db: Session) -> io.StringIO:
    buf = io.StringIO()
    writer = csv.writer(buf)
    now_str = datetime.now(timezone.utc).isoformat()

    if report_type == "predictions":
        writer.writerow(
            [
                "EmployeeID",
                "Department",
                "JobRole",
                "MonthlyIncome",
                "OverTime",
                "JobSatisfaction",
                "YearsAtCompany",
                "ActualAttrition",
                "EstimatedProbability",
                "RiskCategory",
                "ModelVersion",
                "GeneratedAtUTC",
            ]
        )
        for emp in db.query(Employee).order_by(Employee.id.asc()).all():
            writer.writerow(
                [
                    emp.id,
                    emp.Department,
                    emp.JobRole,
                    emp.MonthlyIncome,
                    emp.OverTime,
                    emp.JobSatisfaction,
                    emp.YearsAtCompany,
                    emp.attrition_actual or "N/A",
                    emp.latest_probability if emp.latest_probability is not None else "N/A",
                    emp.latest_risk_category or "N/A",
                    ml_service.model_version,
                    now_str,
                ]
            )
    elif report_type == "model":
        ann = ml_service.metrics.get("ann", {})
        lr = ml_service.metrics.get("logistic_regression", {})
        writer.writerow(["Algorithm", "Accuracy", "Precision", "Recall", "F1_Score", "ROC_AUC", "ModelVersion", "GeneratedAtUTC"])
        writer.writerow(["ANN (Keras)", ann.get("accuracy"), ann.get("precision"), ann.get("recall"), ann.get("f1_score"), ann.get("roc_auc"), ml_service.model_version, now_str])
        writer.writerow(["Logistic Regression", lr.get("accuracy"), lr.get("precision"), lr.get("recall"), lr.get("f1_score"), lr.get("roc_auc"), ml_service.model_version, now_str])
    else:
        employees = db.query(Employee).all()
        analytics = _build_analytics_payload(employees, [])
        writer.writerow(["Department", "TotalEmployees", "HistoricalAttritionCount", "HistoricalAttritionRatePct", "EstimatedHighRiskCount", "GeneratedAtUTC"])
        for row in analytics["department_attrition"]:
            writer.writerow([row["department"], row["total"], row["attrition_count"], row["attrition_rate"], row["high_risk_count"], now_str])

    buf.seek(0)
    return buf


def _generate_pdf_bytes(report_type: str, db: Session) -> io.BytesIO:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=letter)
    styles = getSampleStyleSheet()
    elements = []

    now_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    employees = db.query(Employee).all()
    analytics = _build_analytics_payload(employees, [])
    ann = ml_service.metrics.get("ann", {})
    lr = ml_service.metrics.get("logistic_regression", {})
    dataset_info = ml_service.metrics.get("dataset", {})

    elements.append(Paragraph(f"AttritionIQ - {report_type.title()} Report", styles["Title"]))
    elements.append(Paragraph(f"Generated: {now_str} | Model Version: {ml_service.model_version}", styles["Normal"]))
    elements.append(
        Paragraph(
            f"Dataset: {dataset_info.get('filename', 'IBM HR Analytics')} | "
            f"Analyzed Employees (DB): {analytics['total_employees']} | "
            f"Historical Attrition Rate: {analytics['actual_attrition_rate']}%",
            styles["Normal"],
        )
    )
    elements.append(Spacer(1, 14))

    elements.append(Paragraph("Model Evaluation Summary (Held-Out Test Set)", styles["Heading2"]))
    model_table = Table(
        [
            ["Algorithm", "Accuracy", "Precision", "Recall", "F1-Score", "ROC-AUC"],
            [
                "ANN (Keras)",
                str(ann.get("accuracy", "N/A")),
                str(ann.get("precision", "N/A")),
                str(ann.get("recall", "N/A")),
                str(ann.get("f1_score", "N/A")),
                str(ann.get("roc_auc", "N/A")),
            ],
            [
                "Logistic Regression",
                str(lr.get("accuracy", "N/A")),
                str(lr.get("precision", "N/A")),
                str(lr.get("recall", "N/A")),
                str(lr.get("f1_score", "N/A")),
                str(lr.get("roc_auc", "N/A")),
            ],
        ]
    )
    model_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E293B")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    elements.append(model_table)
    elements.append(Spacer(1, 14))

    elements.append(Paragraph("Department Summary", styles["Heading2"]))
    dept_rows = [["Department", "Headcount", "Hist. Attrition %", "Est. High Risk"]]
    for d in analytics["department_attrition"]:
        dept_rows.append(
            [d["department"], str(d["total"]), f"{d['attrition_rate']}%", str(d["high_risk_count"])]
        )
    dept_table = Table(dept_rows)
    dept_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#312E81")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    elements.append(dept_table)
    elements.append(Spacer(1, 16))

    elements.append(Paragraph("Model Limitations & Responsible AI Notice", styles["Heading2"]))
    elements.append(Paragraph(LIMITATIONS_NOTICE, styles["Normal"]))
    elements.append(Spacer(1, 6))
    elements.append(Paragraph(RESPONSIBLE_HR_GUIDANCE, styles["Normal"]))

    doc.build(elements)
    buf.seek(0)
    return buf


@router.get("/export")
def export_report(
    format: Literal["csv", "pdf"] = Query("csv"),
    report_type: Literal["predictions", "analytics", "model"] = Query("predictions"),
    db: Session = Depends(get_db),
):
    """Generate and stream a downloadable CSV or PDF report."""
    filename = f"attritioniq_{report_type}_report.{format}"
    if format == "csv":
        stream = _generate_csv_stream(report_type, db)
        return StreamingResponse(
            iter([stream.getvalue()]),
            media_type="text/csv",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )

    pdf_buf = _generate_pdf_bytes(report_type, db)
    return StreamingResponse(
        pdf_buf,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
