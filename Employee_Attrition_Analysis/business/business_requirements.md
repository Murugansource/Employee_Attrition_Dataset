# Business Requirements Document (BRD)

## 1. Document Control
- **Project Title:** Workforce Retention Intelligence: Data-Driven Employee Attrition Analysis & Executive Decision Support System
- **Document Version:** 1.0
- **Milestone:** Milestone 1 – Business Understanding and Requirements
- **Primary Data Source:** `backend/data/raw/Employee_Attrition_DataSet.csv` (10,000 records, `EMP0000`–`EMP9999`, 14 attributes)
- **Target Stakeholders:** HR Manager, HR Analyst, Department Manager, Executive Management

---

## 2. Executive Summary & Business Need
Unplanned employee attrition erodes organizational productivity, inflates hiring and onboarding expenses, and threatens institutional knowledge retention. This Business Requirements Document (BRD) defines the business, analytical, reporting, and operational requirements needed to transform raw HR records into an automated analytics pipeline and interactive executive dashboard.

The solution must enable stakeholders to quantify attrition across all 7 departments (`Sales`, `Finance`, `HR`, `IT`, `Engineering`, `Operations`, `Marketing`) and 5 job levels (`1`–`5`), isolate root causes across compensation, workload, satisfaction, commute, training, and career progression, and deliver decision-ready insights through structured reports and web views.

---

## 3. Stakeholder Requirements Summary
| Stakeholder | Core Business Need | Key System Capabilities Required |
|---|---|---|
| **HR Manager** | Understand drivers of voluntary turnover to design targeted retention programs | Attrition KPIs, driver rankings, pay/promotion equity views, satisfaction & work-life balance analysis |
| **HR Analyst** | Maintain clean, validated data and reproducible statistical outputs | Automated data quality checks, preprocessing pipeline, univariate/bivariate/multivariate analytics, JSON/CSV exports |
| **Department Manager** | Monitor team-level attrition, burnout, and high-performer risk | Department-filtered views, overtime vs. attrition breakdown, performance & training distribution |
| **Management** | Track enterprise workforce health and approve strategic budget investments | Executive summary dashboard, department benchmarking, workforce demographics & tenure distribution |

---

## 4. Source Data Requirements
The system must ingest and validate `Employee_Attrition_DataSet.csv` containing the following 14 columns:

| # | Column Name | Expected Type | Valid Domain / Constraints | Role in Analysis |
|---|---|---|---|---|
| 1 | `EmployeeID` | String | Unique ID (`EMP0000`–`EMP9999`), non-null | Primary record identifier & duplicate check key |
| 2 | `Age` | Integer | Observed `22`–`60` | Demographic & age-band attrition analysis |
| 3 | `Department` | String | `Sales`, `Finance`, `HR`, `IT`, `Engineering`, `Operations`, `Marketing` | Organizational segmentation |
| 4 | `JobLevel` | Integer | `1` to `5` | Seniority / career-tier segmentation |
| 5 | `YearsAtCompany` | Integer | `>= 0` (observed `0`–`35`) | Tenure cohort & early-attrition analysis |
| 6 | `MonthlyIncome` | Integer / Float | `> 0` (observed `3000`–`21410`) | Compensation equity & income-band analysis |
| 7 | `JobSatisfaction` | Integer | `1` to `5` | Engagement & satisfaction driver analysis |
| 8 | `WorkLifeBalance` | Integer | `1` to `4` | Well-being & balance driver analysis |
| 9 | `OverTime` | String | `Yes` / `No` | Workload & burnout impact analysis |
| 10 | `DistanceFromHome` | Float | `> 0` (observed `1.0`–`50.0`) | Commute burden & retention analysis |
| 11 | `PromotionLast5Years` | String | `Yes` / `No` | Career progression & stagnation analysis |
| 12 | `PerformanceRating` | Integer | `1` to `4` | High-performer retention & merit alignment |
| 13 | `TrainingHoursLastYear` | Integer | `>= 0` | Upskilling & L&D effectiveness analysis |
| 14 | `Attrition` | String | `Yes` / `No` | Target outcome variable |

---

## 5. Detailed Business Requirements

### 5.1 Data Ingestion, Validation & Preprocessing Requirements
- **BR-01 (Data Ingestion & Profiling):** The system shall load `Employee_Attrition_DataSet.csv` reliably and generate a dataset overview (row count, column schema, data types, summary statistics).
- **BR-02 (Data Quality Auditing):** The system shall automatically inspect for missing values, duplicate `EmployeeID` or full-row duplicates, inconsistent categorical labels (e.g., casing/whitespace in `Department`, `OverTime`, `PromotionLast5Years`, `Attrition`), and numerical outliers (`MonthlyIncome`, `DistanceFromHome`, `TrainingHoursLastYear`, `YearsAtCompany`).
- **BR-03 (Data Cleaning & Artifact Output):** The system shall output a validated, cleaned dataset (`backend/data/processed/cleaned_employee_data.csv`) and a structured quality audit (`backend/data/output/data_quality_report.csv`).
- **BR-04 (Derived Analytical Bands):** To support business reporting, preprocessing/transformation shall support standardized analytical groupings (e.g., age brackets, tenure cohorts, income brackets, commute distance bands, and training hour tiers) without altering raw source integrity.

### 5.2 Analytical & Insight Generation Requirements
- **BR-05 (Descriptive & Univariate Analysis):** The system shall compute distribution metrics (counts, percentages, mean, median, std, min, max, quartiles) for every workforce attribute.
- **BR-06 (Attrition Rate Benchmarking):** The system shall calculate overall attrition rate and attrition rates segmented by `Department`, `JobLevel`, `Age` group, `YearsAtCompany` cohort, `OverTime`, `PromotionLast5Years`, `JobSatisfaction`, `WorkLifeBalance`, and `PerformanceRating`.
- **BR-07 (Bivariate & Multivariate Risk Analysis):** The system shall quantify interaction effects—such as `OverTime` × `WorkLifeBalance`, `Department` × `MonthlyIncome` × `JobLevel`, `PerformanceRating` × `PromotionLast5Years` × `YearsAtCompany`, and `DistanceFromHome` × `OverTime`—against `Attrition`.
- **BR-08 (Correlation & Driver Ranking):** The system shall compute statistical correlations and association strengths between numeric/encoded features and `Attrition` to rank primary turnover drivers.
- **BR-09 (Structured Analytical Export):** All computed analytical metrics shall be persisted in `backend/data/output/analysis_results.json` for downstream API consumption and report generation.

### 5.3 Visualization & Dashboard Requirements
- **BR-10 (Standardized Visual Charts):** The backend visualization layer and frontend dashboard shall support bar charts, pie/donut charts, line charts, histograms, boxplots, and correlation heatmaps.
- **BR-11 (Multi-Page Interactive Dashboard):** The frontend (`frontend/`) shall provide dedicated analytical views aligned with stakeholder workflows:
  1. `index.html` / `overview.html`: Executive workforce & attrition KPI summary
  2. `attrition.html`: Deep-dive attrition drivers and risk segments
  3. `department.html`: Department-level comparison (`Sales`, `Finance`, `HR`, `IT`, `Engineering`, `Operations`, `Marketing`)
  4. `salary.html`: Compensation (`MonthlyIncome`) distribution, pay-band, and retention analysis
  5. `satisfaction.html`: `JobSatisfaction`, `WorkLifeBalance`, and `OverTime` well-being analysis
  6. `performance.html`: `PerformanceRating`, `PromotionLast5Years`, and `TrainingHoursLastYear` analysis
  7. `workforce.html`: Demographics (`Age`, `YearsAtCompany`, `JobLevel`, `DistanceFromHome`) composition
- **BR-12 (Dynamic Filtering):** Stakeholders must be able to filter dashboard metrics and charts interactively (e.g., by `Department`, `JobLevel`, `OverTime`, and `Attrition` status).

### 5.4 Reporting, API & Quality Assurance Requirements
- **BR-13 (RESTful Data Service):** The backend API (`backend/api/`) shall serve summary KPIs, filtered datasets, and chart-ready JSON payloads from processed outputs.
- **BR-14 (Executive & Domain Reports):** The system shall maintain structured analytical reports in `reports/` (`executive_summary.md`, `attrition_report.md`, `department_report.md`, `salary_report.md`, `satisfaction_report.md`, `overtime_report.md`, `promotion_report.md`, `performance_report.md`, `workforce_report.md`, `business_insights.md`).
- **BR-15 (Automated Verification & Logging):** Core data loading, cleaning, analysis, and API routes shall be covered by automated tests (`tests/`) and operational logging (`logs/project.log`).

---

## 6. Business Rules & Constraints
1. **Privacy & Aggregation:** Individual employee identifiers (`EmployeeID`) shall be used for record uniqueness and audit traceability in backend processing, while executive dashboards and reports shall present aggregated/anonymized insights unless authorized for HR case review.
2. **Data Integrity:** Raw data in `backend/data/raw/Employee_Attrition_DataSet.csv` is read-only and must never be overwritten by preprocessing scripts.
3. **Traceability:** Every KPI displayed on the frontend or cited in `reports/` must trace directly to `cleaned_employee_data.csv` and `analysis_results.json`.

---

## 7. Expected Business Outcomes & Acceptance Criteria
- **Outcome 1:** 100% of business questions in `business/business_questions.md` are answerable using the 14 dataset columns and documented analytical modules.
- **Outcome 2:** HR Manager and Management gain a clear ranked list of attrition drivers and department-level hotspots to guide retention budgeting.
- **Outcome 3:** Department Managers receive actionable team indicators covering overtime, satisfaction, promotion stagnation, and high-performer attrition risk.
- **Outcome 4:** HR Analyst operates a fully automated, tested, and logged pipeline from raw CSV ingestion to dashboard-ready JSON and markdown reports.
