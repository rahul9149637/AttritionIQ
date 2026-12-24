# AttritionIQ – AI-Powered Employee Attrition Prediction System

**AttritionIQ** is a full-stack AIML academic mini-project that estimates employee attrition risk using an **Artificial Neural Network (ANN)** built with TensorFlow/Keras, served via **FastAPI**, persisted in **SQLite (SQLAlchemy)**, and visualized in an enterprise **React + Vite + Tailwind CSS** analytics dashboard.

> **Responsible AI Principle:** AttritionIQ is designed strictly for voluntary, human-reviewed organizational analysis. It does **not** claim to know an employee's personal intentions and must **never** be used for automated employment decisions (firing, rejecting, penalizing, or ranking).

---

## 1. Problem Statement
Employee attrition disrupts team continuity, increases hiring and onboarding costs, and lowers institutional knowledge. Traditional HR reporting is purely reactive (analyzing exits after they happen). **AttritionIQ** combines historical workforce analytics with a trained Artificial Neural Network to surface organizational risk patterns and explainable feature associations—while enforcing strict ethical and privacy safeguards.

---

## 2. Objectives
- Build an end-to-end ANN binary classification pipeline on the IBM HR Analytics dataset without data leakage.
- Compare the ANN against a Logistic Regression baseline using Accuracy, Precision, Recall, F1-Score, ROC-AUC, and Confusion Matrix.
- Provide a real-time FastAPI inference & management API backed by SQLite + SQLAlchemy.
- Deliver an interactive enterprise React dashboard with:
  - Executive Analytics (clearly separating historical attrition from model-estimated risk)
  - Validated Single Employee Prediction with per-prediction feature explanations
  - Full Employee CRUD (Search, Filter, Pagination, Add, Edit, Detail View, Delete)
  - Interactive Workforce Analytics, Model Performance, Explainable AI, and Responsible AI governance
  - Secure CSV Upload, Schema Validation, Batch Prediction, and CSV/PDF Report Exports

---

## 3. System Architecture

```text
┌──────────────────────────────────────────────────────────────────┐
│                 Frontend (React + Vite + Tailwind)               │
│  Dashboard | Predict | Employees | Analytics | Model Perf | XAI  │
│  Datasets  | Reports | Responsible AI                            │
└───────────────────────────────┬──────────────────────────────────┘
                                │ REST (JSON / Multipart / Blob)
                                ▼
┌──────────────────────────────────────────────────────────────────┐
│                   Backend (FastAPI + Pydantic v2)                │
│  /api/health      /api/predict        /api/predict/batch         │
│  /api/employees   /api/analytics/*    /api/model/*               │
│  /api/dataset/upload                  /api/reports/export        │
└──────────────┬──────────────────────────────────┬────────────────┘
               │                                  │
               ▼                                  ▼
┌──────────────────────────────┐   ┌───────────────────────────────┐
│   SQLite + SQLAlchemy ORM    │   │   ML Inference Artifacts      │
│   - employees                │   │   - ann_model.keras           │
│   - prediction_history       │   │   - preprocessor.joblib       │
│   - dataset_metadata         │   │   - lr_baseline.joblib        │
│   - model_metadata           │   │   - metrics.json              │
└──────────────────────────────┘   │   - feature_importance.json   │
                                   └───────────────────────────────┘
```

---

## 4. Technology Stack
- **Frontend:** React 18, Vite 6, Tailwind CSS, Framer Motion, Recharts, Lucide React, Axios, React Router, React Hook Form + Zod, Vitest + React Testing Library
- **Backend:** Python 3.11, FastAPI, Pydantic v2, SQLAlchemy 2.0, SQLite, ReportLab
- **Machine Learning:** TensorFlow/Keras, Scikit-learn (`ColumnTransformer`, `StandardScaler`, `OneHotEncoder`, `LogisticRegression`, `permutation_importance`), Pandas, NumPy, Joblib
- **Testing:** Pytest, HTTPX / FastAPI `TestClient`, Vitest

---

## 5. Dataset Details
- **Source:** IBM HR Analytics Employee Attrition Dataset (`WA_Fn-UseC_-HR-Employee-Attrition.csv`)
- **Size:** 1,470 rows, 35 original columns (`16.12%` historical attrition rate)
- **Split:** Stratified 70% Train (`1,029`) / 15% Validation (`220`) / 15% Test (`221`)
- **Feature Selection & Privacy:**
  - **Excluded Identifiers & Constants:** `EmployeeNumber`, `EmployeeCount`, `Over18`, `StandardHours`
  - **Excluded Sensitive Attributes:** `Age`, `Gender`, `MaritalStatus` (excluded from model inputs; reserved only for held-out Fairness Auditing)
  - **Model Input Features:** 27 validated features (22 numeric + 5 categorical → 45 encoded features after `OneHotEncoder`)

---

## 6. ANN Architecture
- **Input Layer:** 45 preprocessed features (`StandardScaler` for numeric, `OneHotEncoder` for categorical)
- **Hidden Layer 1:** `Dense(64, activation="relu")` + `Dropout(0.3)`
- **Hidden Layer 2:** `Dense(32, activation="relu")` + `Dropout(0.2)`
- **Output Layer:** `Dense(1, activation="sigmoid")`
- **Training:** `Adam(lr=0.001)`, `binary_crossentropy`, balanced class weights, `EarlyStopping(monitor="val_loss", patience=10, restore_best_weights=True)`
- **Validation-Selected Thresholds:** Decision threshold `0.45` (F1-maximizing on validation set); Low `< 0.30`, Medium `0.30–0.60`, High `>= 0.60`

---

## 7. Installation & Execution

### Prerequisites
- Python 3.11 (recommended for TensorFlow 2.18 on Windows)
- Node.js 18+ and npm
- IBM HR CSV placed at `AttritionIQ/backend/data/WA_Fn-UseC_-HR-Employee-Attrition.csv`

### Backend Setup & Training
```powershell
cd AttritionIQ\backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Train the ANN and Logistic Regression baseline
python -m ml.training.train_ann

# Run all backend & ML automated tests (16 tests)
python -m pytest tests/ -v

# Start FastAPI server
uvicorn app.main:app --reload
```
Backend API docs will be available at `http://127.0.0.1:8000/docs`.

### Frontend Setup & Execution
```powershell
cd AttritionIQ\frontend
npm install

# Run frontend component tests
npm test

# Start Vite development server
npm run dev
```
Open `http://localhost:5173` in your browser.

---

## 8. API Documentation
| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/health` | Service health and ML artifact readiness |
| `POST` | `/api/predict` | Single employee prediction + local feature contributions |
| `POST` | `/api/predict/batch` | Batch prediction on validated records |
| `GET` | `/api/employees` | Paginated, searchable, filterable employee list |
| `POST` | `/api/employees` | Create employee & compute initial risk estimate |
| `GET` | `/api/employees/{id}` | Employee details + prediction history |
| `PUT` | `/api/employees/{id}` | Update employee & refresh risk estimate |
| `DELETE` | `/api/employees/{id}` | Delete employee record |
| `GET` | `/api/analytics/overview` | Executive dashboard KPIs and distributions |
| `GET` | `/api/analytics/departments` | Filtered workforce analytics |
| `GET` | `/api/model/metrics` | ANN vs. Logistic Regression metrics, ROC, confusion matrix, fairness audit |
| `GET` | `/api/model/importance` | Global permutation feature importance |
| `POST` | `/api/dataset/upload` | Secure CSV upload, schema validation & optional batch prediction |
| `GET` | `/api/reports/export` | Download CSV or PDF reports (`format=csv\|pdf&report_type=predictions\|analytics\|model`) |

---

## 9. Model Evaluation (Held-Out Test Set, n = 221)

| Metric | ANN (Keras) | Logistic Regression |
|---|---|---|
| **Accuracy** | 77.38% (`0.7738`) | 74.66% (`0.7466`) |
| **Precision** | 39.71% (`0.3971`) | 36.11% (`0.3611`) |
| **Recall** | 75.00% (`0.7500`) | 72.22% (`0.7222`) |
| **F1-Score** | 51.92% (`0.5192`) | 48.15% (`0.4815`) |
| **ROC-AUC** | `0.8090` | `0.8150` |

- **ANN Confusion Matrix:** `[[144, 41], [9, 27]]` (TN=144, FP=41, FN=9, TP=27)
- **Logistic Regression Confusion Matrix:** `[[139, 46], [10, 26]]` (TN=139, FP=46, FN=10, TP=26)

---

## 10. Screenshots
*(Add screenshots of the running application here for your academic report:)*
- Executive Dashboard (`/`)
- Employee Prediction & Explanations (`/predict`)
- Model Performance & ROC Curves (`/model-performance`)
- Responsible AI & Fairness Audit (`/responsible-ai`)

---

## 11. Limitations
- Trained on a 1,470-row historical IBM HR dataset; patterns may not generalize to all industries or geographies.
- Statistical associations do not imply causation and cannot capture unmeasured personal life events.
- Moderate precision (`39.71%`) reflects class imbalance (`16.12%` positive class) and prioritizes higher recall (`75.00%`) so potential organizational risk signals are not missed.

---

## 12. Future Enhancements
- Role-based authentication (JWT) for access-controlled HR & fairness auditing.
- Alembic database migrations for production schema evolution.
- Longitudinal tracking of retention interventions and calibration monitoring over time.
