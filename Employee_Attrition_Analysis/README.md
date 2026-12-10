# Workforce Retention Intelligence: Employee Attrition Analysis & Executive Decision Support System

## Project Title
**Workforce Retention Intelligence: Data-Driven Employee Attrition Analysis & Executive Decision Support System**

## Professional Project Overview
Employee turnover imposes substantial financial, operational, and cultural costs on an organization—ranging from direct replacement and onboarding expenses to lost institutional knowledge, disrupted team velocity, and reduced morale. This project establishes an end-to-end workforce analytics and decision-support platform built around a structured 10,000-record HR dataset (`Employee_Attrition_DataSet.csv`, records `EMP0000`–`EMP9999`) covering demographics, organizational structure, compensation, tenure, workload, satisfaction, performance, training, and attrition outcomes.

Through systematic data preprocessing, exploratory and multivariate statistical analysis, RESTful backend APIs, and an interactive multi-page executive dashboard, the system uncovers the root causes of voluntary and involuntary attrition across departments (`Sales`, `Finance`, `HR`, `IT`, `Engineering`, `Operations`, `Marketing`) and job levels (`1`–`5`). It empowers **HR Managers**, **HR Analysts**, **Department Managers**, and **Executive Management** to shift from reactive exit tracking to proactive, evidence-based talent retention.

## Dataset Schema (`Employee_Attrition_DataSet.csv`)
| Column | Data Type | Observed Range / Categories |
|---|---|---|
| `EmployeeID` | String (Identifier) | `EMP0000` – `EMP9999` (10,000 employees) |
| `Age` | Integer | `22` – `60` |
| `Department` | Categorical | `Sales`, `Finance`, `HR`, `IT`, `Engineering`, `Operations`, `Marketing` |
| `JobLevel` | Ordinal Integer | `1` – `5` |
| `YearsAtCompany` | Integer | `0` – `35` |
| `MonthlyIncome` | Integer | Monetary monthly salary (observed ~`3,000` – `21,410`) |
| `JobSatisfaction` | Ordinal Integer | `1` – `5` |
| `WorkLifeBalance` | Ordinal Integer | `1` – `4` |
| `OverTime` | Categorical Binary | `Yes`, `No` |
| `DistanceFromHome` | Float | Commute distance (observed `1.0` – `50.0`) |
| `PromotionLast5Years` | Categorical Binary | `Yes`, `No` |
| `PerformanceRating` | Ordinal Integer | `1` – `4` |
| `TrainingHoursLastYear` | Integer | Annual training hours |
| `Attrition` | Categorical Binary (Target) | `Yes`, `No` |

## Milestone 1 Deliverables (`business/`)
- [`business/business_overview.md`](business/business_overview.md) — Project title, professional overview, business overview, and organizational context.
- [`business/business_objectives.md`](business/business_objectives.md) — Measurable business objectives, KPIs, and expected business outcomes.
- [`business/stakeholder_analysis.md`](business/stakeholder_analysis.md) — Stakeholder profiles, decision needs, and RACI alignment for HR Manager, HR Analyst, Department Manager, and Management.
- [`business/business_problems.md`](business/business_problems.md) — Comprehensive Business Problem Statement detailing retention, compensation, workload, career stagnation, and engagement risks.
- [`business/business_requirements.md`](business/business_requirements.md) — Formal Business Requirements Document (BRD).
- [`business/business_questions.md`](business/business_questions.md) — Actionable Business Questions Document mapped explicitly to the 14 dataset columns.
- [`business/project_scope.md`](business/project_scope.md) — Project Scope Document defining in-scope deliverables, out-of-scope boundaries, assumptions, constraints, and milestone roadmap.

## Project Structure
```text
Employee_Attrition_Analysis/
├── business/        # Milestone 1: Business understanding, BRD, problems, questions, scope
├── backend/         # Data ingestion, preprocessing, statistical analysis, charts, API
├── frontend/        # Multi-page HTML/CSS/JS executive analytics dashboard
├── documents/       # Technical specifications, data dictionary, architecture, testing docs
├── reports/         # Analytical markdown reports & executive insights
├── tests/           # Automated unit and API tests
└── logs/            # Application and pipeline execution logs
```

## Setup

Create or activate the project virtual environment, then install dependencies from the workspace root:

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Run the Analysis Pipeline

Place `Employee_Attrition_DataSet.csv` in `backend/data/raw/`, then run:

```powershell
cd Employee_Attrition_Analysis
..\venv\Scripts\python.exe -m backend.main
```

If the CSV is in the workspace-level `dataset/` folder, the Flask dashboard will detect it automatically.

## Run the Dashboard

```powershell
cd Employee_Attrition_Analysis
..\venv\Scripts\python.exe backend\api\routes.py
```

Open `http://127.0.0.1:5000/`. The dashboard also accepts a CSV upload through the **Upload CSV Dataset** button.

## Run Tests

```powershell
cd Employee_Attrition_Analysis
..\venv\Scripts\python.exe -m pytest -q
```
