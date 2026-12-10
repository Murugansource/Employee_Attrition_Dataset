# Business Problem Statement

## 1. Executive Problem Summary
The organization faces ongoing employee turnover across its seven functional departments (`Sales`, `Finance`, `HR`, `IT`, `Engineering`, `Operations`, `Marketing`) and five career tiers (`JobLevel` 1–5). While historical workforce records (`Employee_Attrition_DataSet.csv`, 10,000 employees) capture demographics, compensation, workload, satisfaction, performance, training, and attrition outcomes, the business lacks an analytical framework to diagnose **where**, **why**, and **among which employee segments** attrition is occurring. Without systematic root-cause visibility, retention efforts remain reactive, unfocused, and costly.

---

## 2. Comprehensive Catalog of Business Problems
Based on the available workforce attributes in `Employee_Attrition_DataSet.csv`, the organization faces the following interconnected business problems:

### BP-01: Unquantified & Uneven Departmental Attrition Hotspots
- **Problem:** Leadership does not have a standardized view of how `Attrition` varies across the seven departments (`Sales`, `Finance`, `HR`, `IT`, `Engineering`, `Operations`, `Marketing`) or across `JobLevel` (1–5).
- **Business Impact:** High-churn departments suffer recurring staffing shortages, delayed deliverables, and elevated recruiting overhead, while low-risk teams may receive misplaced attention.
- **Relevant Columns:** `EmployeeID`, `Department`, `JobLevel`, `Attrition`.

### BP-02: Early-Tenure & Entry-Level Retention Leakage
- **Problem:** Entry-level employees (`JobLevel` = 1) and recent hires (`YearsAtCompany` = 0–2, often younger employees in `Age` 22–28) may exit before reaching full productivity.
- **Business Impact:** The organization absorbs full hiring and onboarding costs without realizing positive return on training and ramp-up investment.
- **Relevant Columns:** `Age`, `JobLevel`, `YearsAtCompany`, `TrainingHoursLastYear`, `Attrition`.

### BP-03: Compensation Disparity & Pay Compression Driving Exits
- **Problem:** Employees in the same `Department` or `JobLevel` may experience perceived or real pay inequity in `MonthlyIncome`, or tenured staff may see pay compression relative to newer hires, prompting voluntary departures for higher market pay.
- **Business Impact:** Loss of skilled talent to competitors and escalating replacement salary costs.
- **Relevant Columns:** `MonthlyIncome`, `Department`, `JobLevel`, `YearsAtCompany`, `PerformanceRating`, `Attrition`.

### BP-04: Overtime Burnout & Work-Life Balance Erosion
- **Problem:** Employees working `OverTime = Yes`—especially in high-pressure departments—may experience degraded `WorkLifeBalance` (ratings 1–2) and declining `JobSatisfaction`, leading directly to burnout and resignation.
- **Business Impact:** Chronic overwork creates a vicious cycle where each exit increases overtime burden on remaining teammates, accelerating secondary attrition.
- **Relevant Columns:** `OverTime`, `WorkLifeBalance`, `JobSatisfaction`, `Department`, `JobLevel`, `Attrition`.

### BP-05: Low Job Satisfaction & Disengagement Risk
- **Problem:** Employees reporting low `JobSatisfaction` (scores 1–2 on a 1–5 scale) represent a silent flight risk that is currently not tracked alongside operational indicators like tenure, pay, and overtime.
- **Business Impact:** Disengaged employees reduce team productivity and customer/stakeholder satisfaction before eventually exiting.
- **Relevant Columns:** `JobSatisfaction`, `WorkLifeBalance`, `OverTime`, `MonthlyIncome`, `Department`, `Attrition`.

### BP-06: Career Stagnation & Promotion Bottlenecks
- **Problem:** Long-tenured employees (`YearsAtCompany` ≥ 5) who have not received a promotion (`PromotionLast5Years = No`) despite solid `PerformanceRating` (3–4) may feel career growth is blocked and seek advancement externally.
- **Business Impact:** Attrition of institutional knowledge holders and experienced mid-level contributors (`JobLevel` 2–3) who are hardest to replace.
- **Relevant Columns:** `PromotionLast5Years`, `YearsAtCompany`, `JobLevel`, `PerformanceRating`, `MonthlyIncome`, `Attrition`.

### BP-07: Regrettable Attrition of High Performers
- **Problem:** The organization cannot currently distinguish between regrettable attrition (exits of employees with `PerformanceRating` 3–4) and non-regrettable attrition (ratings 1–2), nor identify whether top performers are under-rewarded or over-worked.
- **Business Impact:** Losing top performers disproportionately degrades innovation, revenue attainment (`Sales`), and technical delivery (`Engineering`, `IT`).
- **Relevant Columns:** `PerformanceRating`, `Attrition`, `MonthlyIncome`, `OverTime`, `PromotionLast5Years`, `Department`.

### BP-08: Commute Burden & Geographic Friction
- **Problem:** Employees facing long commutes (`DistanceFromHome` up to 50.0 units) combined with `OverTime = Yes` or low `WorkLifeBalance` may experience compounding daily strain and higher propensity to leave.
- **Business Impact:** Avoidable exits among otherwise satisfied and productive employees who lack flexible or hybrid work accommodations.
- **Relevant Columns:** `DistanceFromHome`, `WorkLifeBalance`, `OverTime`, `JobSatisfaction`, `Attrition`.

### BP-09: Ineffective or Uneven Training Investment
- **Problem:** It is unclear whether annual training (`TrainingHoursLastYear`) is distributed equitably across departments and job levels, or whether higher training hours improve `PerformanceRating` and reduce `Attrition`.
- **Business Impact:** Suboptimal Learning & Development (L&D) spend—either under-investing in high-risk cohorts or investing in training without retention payoff.
- **Relevant Columns:** `TrainingHoursLastYear`, `Department`, `JobLevel`, `PerformanceRating`, `YearsAtCompany`, `Attrition`.

### BP-10: Data Quality & Fragmented Decision Reporting
- **Problem:** Raw HR records must be systematically validated for missing values, duplicate `EmployeeID`s, inconsistent categorical labels, and numerical outliers before reliable insights can be published to stakeholders.
- **Business Impact:** Decision-makers risk acting on flawed metrics or delaying retention interventions due to distrust in ad-hoc reports.
- **Relevant Columns:** All 14 columns in `Employee_Attrition_DataSet.csv`.

---

## 3. Problem Prioritization Matrix
| Priority | Problem ID | Focus Area | Urgency | Strategic Impact |
|---|---|---|---|---|
| **P1 (Critical)** | BP-01, BP-04, BP-05 | Departmental hotspots, Overtime burnout, Job satisfaction | High | Immediate reduction in preventable turnover |
| **P1 (Critical)** | BP-03, BP-07 | Compensation equity & High-performer retention | High | Protects top talent & revenue/delivery capacity |
| **P2 (High)** | BP-02, BP-06 | Early-tenure leakage & Promotion stagnation | Medium-High | Strengthens onboarding & mid-career pipeline |
| **P2 (High)** | BP-10 | Data quality & automated reporting foundation | High | Prerequisite for trustworthy analytics |
| **P3 (Moderate)** | BP-08, BP-09 | Commute distance friction & Training ROI | Medium | Optimizes L&D spend and workplace flexibility |
