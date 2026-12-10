# Project Scope Document

## 1. Project Title
**Workforce Retention Intelligence: Data-Driven Employee Attrition Analysis & Executive Decision Support System**

---

## 2. Scope Statement
This project encompasses the end-to-end design, data engineering, statistical analysis, API exposure, interactive dashboard visualization, documentation, and testing required to analyze employee attrition across 10,000 employee records (`Employee_Attrition_DataSet.csv`). The system transforms raw HR data into actionable retention intelligence for **HR Managers**, **HR Analysts**, **Department Managers**, and **Executive Management**.

---

## 3. In-Scope Deliverables

### 3.1 Business Understanding & Governance (`business/`)
- Project overview and business context (`business_overview.md`)
- Business objectives, KPIs, and expected business outcomes (`business_objectives.md`)
- Stakeholder analysis and RACI governance (`stakeholder_analysis.md`)
- Business Problem Statement (`business_problems.md`)
- Business Requirements Document / BRD (`business_requirements.md`)
- Business Questions Document with explicit dataset column mapping (`business_questions.md`)
- Project Scope Document (`project_scope.md`)

### 3.2 Data Engineering & Preprocessing (`backend/preprocessing/`, `backend/data/`)
- Ingestion of `Employee_Attrition_DataSet.csv` (`EMP0000`–`EMP9999`, 14 columns)
- Automated profiling, missing value checks, duplicate checks, categorical consistency checks, outlier detection, and feature transformation/binning
- Generation of `cleaned_employee_data.csv` and `data_quality_report.csv`

### 3.3 Statistical & Domain Analysis (`backend/analysis/`)
- Descriptive, univariate, bivariate, multivariate, and correlation analyses
- Domain-specific analytical modules: attrition, department, salary, satisfaction, overtime, promotion, and workforce composition analyses
- Persistence of aggregated findings to `analysis_results.json`

### 3.4 Visualization & Backend API (`backend/visualization/`, `backend/api/`, `backend/config/`)
- Programmatic chart generation (bar, pie, line, histogram, boxplot, heatmap)
- Backend REST API routes and data service serving processed metrics to the frontend
- Centralized configuration (`settings.py`) and execution entrypoint (`main.py`)

### 3.5 Interactive Executive Dashboard (`frontend/`)
- Landing dashboard (`index.html`) and seven dedicated analytical views (`overview.html`, `attrition.html`, `department.html`, `salary.html`, `satisfaction.html`, `performance.html`, `workforce.html`)
- Modular CSS (`style.css`, `dashboard.css`, `charts.css`, `responsive.css`) and JavaScript (`dashboard.js`, `charts.js`, `filters.js`, `api.js`, `reports.js`)

### 3.6 Technical Documentation, Reports & Testing (`documents/`, `reports/`, `tests/`, `logs/`)
- Technical specs (`functional_requirements.md`, `non_functional_requirements.md`, `data_dictionary.md`, `data_connectivity.md`, `data_flow.md`, `system_architecture.md`, `project_structure.md`, `testing_documentation.md`)
- Analytical & executive reports (`executive_summary.md` and 9 domain insight reports)
- Automated unit & integration tests (`test_data_loading.py`, `test_data_cleaning.py`, `test_analysis.py`, `test_api.py`) and pipeline logging (`logs/project.log`)

---

## 4. Out-of-Scope Boundaries
To maintain clear project focus and prevent scope creep, the following items are **explicitly out of scope** for the current project:
1. **Live HRIS / Payroll Write-Back:** No direct integration or bi-directional write-back to external HRIS, ERP, or payroll databases (e.g., Workday, SAP SuccessFactors).
2. **Real-Time Streaming Ingestion:** Analysis operates on batch CSV snapshots (`Employee_Attrition_DataSet.csv`), not real-time event streams.
3. **Production ML Model Serving / Automated HR Decisions:** Predictive attrition scoring, automated alerts, or automated employment actions (hiring, termination, compensation changes) are excluded from the current analytical scope (may be considered as a future phase).
4. **Attributes Outside the 14-Column Dataset:** Factors not captured in `Employee_Attrition_DataSet.csv`—such as gender, marital status, education field, manager ID, interview/exit-survey free text, external market salary benchmarks, or recruitment channel—cannot be analyzed without future data enrichment.
5. **Authentication & Role-Based Access Control (RBAC) Infrastructure:** Enterprise SSO/IAM integration is excluded for the local/prototype analytical portal.

---

## 5. Assumptions, Constraints & Dependencies

### 5.1 Assumptions
- `Employee_Attrition_DataSet.csv` represents a consistent, point-in-time snapshot of the organization's workforce (`EMP0000`–`EMP9999`).
- `Attrition = Yes` indicates an employee who left the organization within the observation window, and `Attrition = No` indicates a retained employee.
- Scale directions in ordinal fields follow standard HR conventions (`JobSatisfaction`: 1=lowest to 5=highest; `WorkLifeBalance`: 1=lowest to 4=highest; `PerformanceRating`: 1=lowest to 4=highest; `JobLevel`: 1=entry to 5=executive/senior), to be verified during EDA.
- `MonthlyIncome` and `DistanceFromHome` use consistent currency and distance units across all departments.

### 5.2 Constraints
- Analytical insights are strictly bounded by the 14 available columns in the dataset; causal claims must be framed as empirical associations unless corroborated by qualitative HR exit interviews.
- No personally identifiable names, emails, or government IDs are stored—only synthetic/internal `EmployeeID` keys (`EMP0000`–`EMP9999`).

### 5.3 Dependencies
- Availability of `Employee_Attrition_DataSet.csv` in `backend/data/raw/`.
- Python runtime environment with data science and API libraries (`pandas`, `numpy`, `matplotlib`, `seaborn`, `scipy`, `flask`, `pytest`).

---

## 6. Milestone Roadmap
| Milestone | Focus | Primary Outputs |
|---|---|---|
| **Milestone 1** | Business Understanding & Requirements | `business/*.md` (Overview, Objectives, Stakeholders, Problems, BRD, Questions, Scope) |
| **Milestone 2** | Technical Specs & Data Preprocessing | `documents/*`, `backend/preprocessing/*`, `cleaned_employee_data.csv`, `data_quality_report.csv` |
| **Milestone 3** | Exploratory & Statistical Analysis | `backend/analysis/*`, `backend/visualization/*`, `analysis_results.json` |
| **Milestone 4** | Backend API & Frontend Dashboard | `backend/api/*`, `frontend/*` |
| **Milestone 5** | Executive & Domain Reporting | `reports/*.md` |
| **Milestone 6** | Testing, Validation & Final Delivery | `tests/*`, `documents/testing_documentation.md`, end-to-end verification |

---

## 7. Risks & Mitigation Plan
| Risk | Likelihood | Impact | Mitigation Strategy |
|---|---|---|---|
| Data anomalies (missing values, outliers, or duplicate IDs) skew KPIs | Medium | High | Implement automated validation and `data_quality_report.csv` before any analysis runs |
| Misinterpretation of correlation as causation by stakeholders | Medium | Medium | Clearly distinguish empirical associations from causal proof in `reports/` and dashboard tooltips |
| Scope creep into predictive ML or external HRIS connectors | Medium | Medium | Enforce Milestone 1 scope boundaries and log future enhancements separately |
| Discrepancies between backend calculations and frontend chart displays | Low | High | Serve all frontend views from a single validated `analysis_results.json` via tested API routes |
