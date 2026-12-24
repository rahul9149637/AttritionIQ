"""Generate AttritionIQ_Video_Pitch.pdf using ReportLab."""

from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer


OUTPUT_PATH = Path(__file__).resolve().parent / "AttritionIQ_Video_Pitch.pdf"


def build_pitch_pdf() -> None:
    doc = SimpleDocTemplate(
        str(OUTPUT_PATH),
        pagesize=letter,
        leftMargin=50,
        rightMargin=50,
        topMargin=50,
        bottomMargin=50,
    )
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "PitchTitle",
        parent=styles["Title"],
        fontSize=20,
        textColor=colors.HexColor("#1E1B4B"),
        spaceAfter=6,
    )
    subtitle_style = ParagraphStyle(
        "PitchSubtitle",
        parent=styles["Normal"],
        fontSize=10,
        textColor=colors.HexColor("#475569"),
        spaceAfter=16,
    )
    heading_style = ParagraphStyle(
        "StepHeading",
        parent=styles["Heading2"],
        fontSize=13,
        textColor=colors.HexColor("#312E81"),
        spaceBefore=12,
        spaceAfter=4,
    )
    meta_style = ParagraphStyle(
        "OnScreen",
        parent=styles["Normal"],
        fontSize=9.5,
        textColor=colors.HexColor("#334155"),
        leftIndent=10,
        spaceAfter=4,
    )
    quote_style = ParagraphStyle(
        "SpokenPitch",
        parent=styles["Normal"],
        fontSize=10.5,
        leading=15,
        textColor=colors.HexColor("#0F172A"),
        leftIndent=14,
        rightIndent=8,
        spaceAfter=10,
    )

    sections = [
        (
            "Before Recording (Quick Setup)",
            "Terminal 1 (Backend, inside AttritionIQ\\backend with venv active): uvicorn app.main:app --reload<br/>"
            "Terminal 2 (Frontend, inside AttritionIQ\\frontend): npm run dev<br/>"
            "Open http://localhost:5173 in full-screen dark mode, and keep http://127.0.0.1:8000/docs open in a second tab.",
            None,
        ),
        (
            "Step 1: Introduction & Problem Statement (0:00 - 0:45)",
            "<b>On Screen:</b> Show the Executive Dashboard (/).",
            '"Hello everyone, I am [Your Name], and this is AttritionIQ — an AI-powered Employee Attrition Prediction System built as a B.Tech AIML project. Employee attrition is expensive and disruptive, yet most HR teams only analyze exits after employees have already left. AttritionIQ combines an Artificial Neural Network (ANN) built with TensorFlow/Keras, a FastAPI backend, a SQLite database, and a React analytics dashboard to surface attrition risk early—while strictly following Responsible AI principles."',
        ),
        (
            "Step 2: Executive Dashboard — Historical vs. Estimated Risk (0:45 - 1:30)",
            "<b>On Screen:</b> Scroll through the Dashboard (/). Hover over the KPI cards and Recharts graphs.",
            '"All metrics on this dashboard come live from our SQLite database—nothing is hardcoded. Notice how we clearly separate Actual Historical Attrition (16.12%) from Model-Estimated Risk Groups (High, Medium, Low) across all 1,470 records. Below, we can inspect department-wise attrition, job satisfaction, overtime impact, work-life balance, job-role distribution, and recent prediction activity."',
        ),
        (
            "Step 3: Live Employee Prediction & Local Explainability (1:30 - 2:30)",
            "<b>On Screen:</b> Open Employee Prediction (/predict). Set OverTime = Yes, JobSatisfaction = 1, MonthlyIncome = 2500, and click Estimate Attrition Risk.",
            '"Here is our validated prediction form built with React Hook Form and Zod. Notice that we only accept 27 job and workplace features—we intentionally exclude personal identifiers like EmployeeNumber and protected demographics like Age, Gender, and MaritalStatus. When I submit, FastAPI runs our saved ColumnTransformer preprocessing pipeline and Keras ANN model—returning the estimated probability, risk category, and the top contributing features pushing risk up or down, alongside a Responsible HR Guidance notice."',
        ),
        (
            "Step 4: Employee Management CRUD (2:30 - 3:15)",
            "<b>On Screen:</b> Open Employee Management (/employees). Search 'Sales' or filter by Department, click the Eye icon to show Prediction History, then briefly show Add/Edit.",
            '"In Employee Management, all records are persisted in SQLite via SQLAlchemy. Analysts can search, filter by department, paginate, add or edit employees—which automatically refreshes their risk estimate—view individual prediction history, and delete records with a confirmation dialog."',
        ),
        (
            "Step 5: Model Performance & Baseline Comparison (3:15 - 4:10)",
            "<b>On Screen:</b> Open Analytics (/analytics) briefly, then open Model Performance (/model-performance).",
            '"To ensure scientific rigor, we split the IBM HR dataset using a stratified 70% Train / 15% Validation / 15% Test split, with balanced class weights and EarlyStopping. Risk thresholds (0.45 decision threshold; &lt;0.30 Low, 0.30-0.60 Medium, &gt;=0.60 High) were tuned strictly on the validation set so the test set remained completely unseen. On the held-out test set, our ANN achieved 77.38% Accuracy, 75.00% Recall, 0.5192 F1-Score, and 0.8090 ROC-AUC, outperforming our Logistic Regression baseline in Accuracy (74.66%), Recall (72.22%), and F1-Score (0.4815). Here you can also see the confusion matrices, ROC curve, and training vs. validation loss curves."',
        ),
        (
            "Step 6: Explainable AI & Responsible AI (4:10 - 4:55)",
            "<b>On Screen:</b> Open Explainable AI (/explainability), toggle OverTime Yes/No, then open Responsible AI (/responsible-ai).",
            '"On the Explainable AI page, we display global permutation importance from the validation set and clearly explain why correlation and model association do not imply causation. On the Responsible AI page, we document data privacy, human-in-the-loop oversight, and our held-out Fairness Audit across Gender, MaritalStatus, and AgeGroup—verifying group prediction rates even though those attributes were excluded from training. Predictions must never be used to fire, penalize, or automatically rank employees."',
        ),
        (
            "Step 7: Dataset Upload, Batch Prediction & Reports (4:55 - 5:35)",
            "<b>On Screen:</b> Open Dataset Management (/datasets), then Reports (/reports), and click Download PDF on Executive Analytics Report.",
            '"HR teams can also upload new CSV files for schema validation, missing-value checks, and batch ANN predictions with downloadable CSV results. On the Reports page, we can export live CSV and PDF executive reports directly from the backend."',
        ),
        (
            "Step 8: Conclusion & Testing Summary (5:35 - 6:00)",
            "<b>On Screen:</b> Show terminal with 16 passed (pytest) and 2 passed (vitest), or return to the Dashboard.",
            '"Finally, the entire system is backed by automated tests—16 passing Pytest backend and ML tests and Vitest frontend component tests. In summary, AttritionIQ demonstrates a production-style, ethically grounded AIML architecture combining TensorFlow/Keras, FastAPI, SQLite, and React. Thank you for watching!"',
        ),
    ]

    elements = [
        Paragraph("AttritionIQ — Video Pitch &amp; Live Demo Script", title_style),
        Paragraph(
            "AI-Powered Employee Attrition Prediction System (ANN + FastAPI + SQLite + React)",
            subtitle_style,
        ),
    ]

    for heading, on_screen, quote in sections:
        elements.append(Paragraph(heading, heading_style))
        elements.append(Paragraph(on_screen, meta_style))
        if quote:
            elements.append(Paragraph(quote, quote_style))
        else:
            elements.append(Spacer(1, 6))

    doc.build(elements)
    print(f"PDF generated: {OUTPUT_PATH}")


if __name__ == "__main__":
    build_pitch_pdf()
