# Stakeholder Analysis

## 1. Purpose
This document identifies and profiles the key business stakeholders for the **Workforce Retention Intelligence: Employee Attrition Analysis & Executive Decision Support System** project. It defines each stakeholder's role, decision-making responsibilities, information needs, relevant dataset dimensions, and governance alignment.

---

## 2. Core Stakeholder Profiles

### 2.1 HR Manager
- **Role Description:** Leads talent retention strategy, compensation & benefits administration, employee engagement programs, and workforce policy design.
- **Primary Goals:**
  - Reduce avoidable voluntary turnover across the organization.
  - Design targeted retention interventions (pay adjustments, promotion reviews, work-life balance programs, training initiatives).
  - Track department-level and job-level workforce health.
- **Key Pain Points:**
  - Lacks empirical proof of which factors (`MonthlyIncome`, `OverTime`, `JobSatisfaction`, `WorkLifeBalance`, `PromotionLast5Years`, `DistanceFromHome`) drive exits most strongly.
  - Cannot easily isolate high-risk segments (e.g., entry-level hires vs. mid-career specialists).
- **Primary Dataset Columns of Interest:** `Attrition`, `Department`, `JobLevel`, `MonthlyIncome`, `JobSatisfaction`, `WorkLifeBalance`, `OverTime`, `PromotionLast5Years`, `TrainingHoursLastYear`, `YearsAtCompany`.
- **Target Deliverables:** `reports/attrition_report.md`, `reports/salary_report.md`, `reports/satisfaction_report.md`, `frontend/pages/attrition.html`, `frontend/pages/salary.html`.

---

### 2.2 HR Analyst
- **Role Description:** Owns HR data ingestion, validation, statistical analysis, reporting automation, and dashboard accuracy.
- **Primary Goals:**
  - Ensure raw HR data (`Employee_Attrition_DataSet.csv`) is audited, cleaned, and free of missing values, duplicates, or inconsistent entries.
  - Execute univariate, bivariate, multivariate, and correlation analyses reliably and reproducibly.
  - Maintain data dictionaries, backend pipelines, and automated analytical outputs (`data_quality_report.csv`, `analysis_results.json`).
- **Key Pain Points:**
  - Manual spreadsheet analysis across 10,000 employee records (`EMP0000`–`EMP9999`) is error-prone and time-consuming.
  - Needs standardized preprocessing rules (outlier detection on `MonthlyIncome`, `DistanceFromHome`, `TrainingHoursLastYear`; type checks across all 14 columns).
- **Primary Dataset Columns of Interest:** All 14 columns (`EmployeeID`, `Age`, `Department`, `JobLevel`, `YearsAtCompany`, `MonthlyIncome`, `JobSatisfaction`, `WorkLifeBalance`, `OverTime`, `DistanceFromHome`, `PromotionLast5Years`, `PerformanceRating`, `TrainingHoursLastYear`, `Attrition`).
- **Target Deliverables:** `backend/preprocessing/*`, `backend/analysis/*`, `backend/data/output/data_quality_report.csv`, `backend/data/output/analysis_results.json`, `documents/data_dictionary.md`.

---

### 2.3 Department Manager
- **Role Description:** Manages day-to-day team operations, workload allocation, performance appraisals, and career coaching within one of the seven departments (`Sales`, `Finance`, `HR`, `IT`, `Engineering`, `Operations`, `Marketing`).
- **Primary Goals:**
  - Monitor attrition trends within their specific department compared to company averages.
  - Identify burnout risks caused by excessive `OverTime`, declining `WorkLifeBalance`, or low `JobSatisfaction`.
  - Retain high performers (`PerformanceRating` 3–4) and allocate training hours (`TrainingHoursLastYear`) and promotions (`PromotionLast5Years`) fairly.
- **Key Pain Points:**
  - Unexpected exits in critical teams disrupt project delivery and overload remaining staff.
  - Lack of visibility into whether team exits stem from local management/workload issues or broader compensation gaps.
- **Primary Dataset Columns of Interest:** `Department`, `Attrition`, `OverTime`, `WorkLifeBalance`, `JobSatisfaction`, `PerformanceRating`, `TrainingHoursLastYear`, `PromotionLast5Years`, `YearsAtCompany`, `JobLevel`.
- **Target Deliverables:** `reports/department_report.md`, `reports/overtime_report.md`, `reports/performance_report.md`, `frontend/pages/department.html`, `frontend/pages/performance.html`.

---

### 2.4 Management (Executive Leadership)
- **Role Description:** C-suite executives, VPs, and business unit heads responsible for organizational strategy, headcount budgeting, operating margins, and long-term talent sustainability.
- **Primary Goals:**
  - Understand organization-wide attrition exposure and its financial/operational impact.
  - Approve strategic budget allocations for compensation realignment, L&D (`TrainingHoursLastYear`), headcount planning, and flexible/hybrid work policies.
  - Track progress against enterprise retention objectives via high-level executive summaries.
- **Key Pain Points:**
  - Needs concise, decision-ready executive KPIs rather than granular raw tables.
  - Requires clarity on structural risks (e.g., senior leadership pipeline stability at `JobLevel` 4–5 vs. high churn at `JobLevel` 1–2).
- **Primary Dataset Columns of Interest:** `Attrition`, `Department`, `JobLevel`, `MonthlyIncome`, `YearsAtCompany`, `Age`, `PerformanceRating`, `PromotionLast5Years`.
- **Target Deliverables:** `reports/executive_summary.md`, `reports/business_insights.md`, `reports/workforce_report.md`, `frontend/index.html`, `frontend/pages/overview.html`, `frontend/pages/workforce.html`.

---

## 3. Stakeholder Matrix & RACI Governance

### 3.1 Stakeholder Needs & Influence Summary
| Stakeholder | Influence / Power | Interest Level | Engagement Cadence | Primary Decision Supported |
|---|---|---|---|---|
| **Management** | High | High | Monthly / Quarterly | Budget allocation, compensation policy, enterprise retention targets |
| **HR Manager** | High | High | Weekly / Monthly | Retention program design, pay-band calibration, engagement initiatives |
| **Department Manager** | Medium-High | High | Bi-weekly / Monthly | Overtime balancing, team coaching, promotion nominations, training plans |
| **HR Analyst** | Medium | High | Daily / Continuous | Data validation, pipeline execution, exploratory/statistical reporting |

### 3.2 RACI Matrix for Project Phases
*(R = Responsible, A = Accountable, C = Consulted, I = Informed)*

| Project Activity | HR Manager | HR Analyst | Department Manager | Management |
|---|---|---|---|---|
| Business Understanding & Requirements (Milestone 1) | **A / R** | **R** | **C** | **A / C** |
| Data Quality Audit & Preprocessing | **I** | **R / A** | **I** | **I** |
| Exploratory & Statistical Attrition Analysis | **C** | **R** | **C** | **I** |
| Compensation & Promotion Benchmarking | **R / A** | **R** | **C** | **A** |
| Dashboard & API Validation (UAT) | **R** | **R** | **C** | **I** |
| Retention Action Plan Execution | **R / A** | **C** | **R** | **A** |
| Executive KPI Review & Outcome Tracking | **R** | **C** | **C** | **A** |
