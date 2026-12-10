# Business Overview

## 1. Project Title
**Workforce Retention Intelligence: Data-Driven Employee Attrition Analysis & Executive Decision Support System**

---

## 2. Professional Project Overview
In knowledge-driven and customer-facing enterprises, talent stability is a primary determinant of operational continuity, service quality, and financial performance. Unplanned employee attrition creates compounding costs: direct recruitment and agency fees, onboarding and training investments, temporary productivity dips, overtime pressure on remaining staff, and permanent loss of institutional expertise.

The **Workforce Retention Intelligence** project transforms raw human resources records (`Employee_Attrition_DataSet.csv`, covering 10,000 employee records from `EMP0000` to `EMP9999`) into a structured, reproducible analytics pipeline and interactive executive decision-support system. By examining relationships across employee demographics (`Age`, `DistanceFromHome`), organizational placement (`Department`, `JobLevel`, `YearsAtCompany`), compensation (`MonthlyIncome`), workload and well-being (`OverTime`, `WorkLifeBalance`, `JobSatisfaction`), and talent development (`PerformanceRating`, `PromotionLast5Years`, `TrainingHoursLastYear`), the system identifies the primary drivers of `Attrition` and translates statistical findings into targeted retention policies.

---

## 3. Business Overview

### 3.1 Organizational Context
The organization operates across seven core business functions represented in the workforce dataset:
- **Engineering** — Technical product development, architecture, and delivery.
- **Sales** — Revenue generation, account management, and commercial growth.
- **Operations** — Core service execution, process delivery, and day-to-day continuity.
- **IT** — Enterprise infrastructure, internal systems, security, and technical support.
- **Finance** — Financial planning, accounting, compliance, and risk management.
- **Marketing** — Brand positioning, demand generation, and market intelligence.
- **HR (Human Resources)** — Talent acquisition, employee relations, compensation, and organizational development.

Across these seven departments, employees span five career tiers (`JobLevel` 1 through 5), ranging from entry-level contributors (`YearsAtCompany` = `0`, `Age` = `22`) to senior leaders and tenured specialists (`YearsAtCompany` up to `35`, `Age` up to `60`).

### 3.2 Current Business Challenge
While HR maintains historical records of employee attributes and attrition outcomes (`Attrition` = `Yes` / `No`), leadership currently lacks:
1. **Visibility into Attrition Hotspots:** No consolidated breakdown of attrition rates by `Department`, `JobLevel`, tenure cohort (`YearsAtCompany`), or age bracket (`Age`).
2. **Root-Cause Attribution:** Limited empirical clarity on whether turnover is driven primarily by pay compression (`MonthlyIncome`), chronic overtime (`OverTime`), poor `WorkLifeBalance`, low `JobSatisfaction`, long commutes (`DistanceFromHome`), stalled progression (`PromotionLast5Years`), or insufficient upskilling (`TrainingHoursLastYear`).
3. **High-Performer & Early-Tenure Risk Blind Spots:** Inability to isolate whether high performers (`PerformanceRating` 3–4) or early-tenure hires (`YearsAtCompany` ≤ 2) are exiting disproportionately.
4. **Decision-Ready Reporting:** Absence of self-service dashboards and standardized executive reports tailored to **HR Managers**, **HR Analysts**, **Department Managers**, and **Executive Management**.

### 3.3 Strategic Value of the Initiative
By establishing a unified analytical foundation, the organization can move from reactive backfilling of vacated roles to proactive, segment-specific retention interventions—optimizing compensation budgets, rebalancing overtime workloads, calibrating promotion cycles, and targeting training investments where they yield the highest retention ROI.

---

## 4. Dataset Context at a Glance
- **Source File:** `backend/data/raw/Employee_Attrition_DataSet.csv`
- **Granularity:** One row per employee (`EmployeeID`: `EMP0000`–`EMP9999`, 10,000 records)
- **Feature Domains (14 Columns):**
  - **Identifier:** `EmployeeID`
  - **Demographics & Commute:** `Age`, `DistanceFromHome`
  - **Role & Tenure:** `Department`, `JobLevel`, `YearsAtCompany`
  - **Compensation:** `MonthlyIncome`
  - **Engagement & Workload:** `JobSatisfaction` (1–5), `WorkLifeBalance` (1–4), `OverTime` (`Yes`/`No`)
  - **Growth & Performance:** `PromotionLast5Years` (`Yes`/`No`), `PerformanceRating` (1–4), `TrainingHoursLastYear`
  - **Target Outcome:** `Attrition` (`Yes`/`No`)
