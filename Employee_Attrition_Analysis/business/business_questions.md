# Business Questions Document & Dataset Column Mapping

## 1. Purpose
This document defines all business questions that can be answered using `Employee_Attrition_DataSet.csv` (`EMP0000`–`EMP9999`, 10,000 records, 14 columns). Each business question is explicitly mapped to:
- **Relevant Dataset Columns** (exact schema names)
- **Primary Stakeholder(s)** (HR Manager, HR Analyst, Department Manager, Management)
- **Target Analysis Module** (`backend/analysis/*.py`)
- **Actionable Business Outcome**

---

## 2. Dataset Column Reference (14 Columns)
`EmployeeID` · `Age` · `Department` · `JobLevel` · `YearsAtCompany` · `MonthlyIncome` · `JobSatisfaction` · `WorkLifeBalance` · `OverTime` · `DistanceFromHome` · `PromotionLast5Years` · `PerformanceRating` · `TrainingHoursLastYear` · `Attrition`

---

## 3. Business Questions by Analytical Domain

### Domain A: Overall Workforce Baseline & Attrition Overview
| QID | Business Question | Mapped Dataset Columns | Primary Stakeholder(s) | Analysis Module | Expected Decision / Outcome |
|---|---|---|---|---|---|
| **BQ-01** | What is the organization's overall headcount and baseline employee attrition rate (`Attrition = Yes` vs. `No`)? | `EmployeeID`, `Attrition` | Management, HR Manager | `descriptive_analysis.py`, `attrition_analysis.py` | Establishes the enterprise retention baseline and total turnover exposure. |
| **BQ-02** | Which factors across the workforce exhibit the strongest statistical correlation with `Attrition`? | `Attrition`, `Age`, `JobLevel`, `YearsAtCompany`, `MonthlyIncome`, `JobSatisfaction`, `WorkLifeBalance`, `OverTime`, `DistanceFromHome`, `PromotionLast5Years`, `PerformanceRating`, `TrainingHoursLastYear` | HR Analyst, HR Manager | `correlation_analysis.py`, `multivariate_analysis.py` | Ranks top attrition drivers to focus budget and policy interventions. |

---

### Domain B: Department & Organizational Structure Analysis
| QID | Business Question | Mapped Dataset Columns | Primary Stakeholder(s) | Analysis Module | Expected Decision / Outcome |
|---|---|---|---|---|---|
| **BQ-03** | How is total headcount distributed across the seven departments (`Sales`, `Finance`, `HR`, `IT`, `Engineering`, `Operations`, `Marketing`)? | `EmployeeID`, `Department` | Management, HR Manager | `workforce_analysis.py`, `department_analysis.py` | Clarifies workforce concentration and departmental scale. |
| **BQ-04** | Which departments experience the highest absolute attrition counts and highest percentage attrition rates? | `EmployeeID`, `Department`, `Attrition` | Management, HR Manager, Department Manager | `department_analysis.py`, `attrition_analysis.py` | Identifies departmental turnover hotspots requiring immediate action. |
| **BQ-05** | Within high-attrition departments, which `JobLevel` tiers (1–5) account for the largest share of exits? | `Department`, `JobLevel`, `Attrition` | Department Manager, HR Manager | `department_analysis.py`, `multivariate_analysis.py` | Pinpoints whether departmental churn is entry-level, mid-level, or senior. |
| **BQ-06** | How do average `MonthlyIncome`, `JobSatisfaction`, `WorkLifeBalance`, and `OverTime` rates differ across departments? | `Department`, `MonthlyIncome`, `JobSatisfaction`, `WorkLifeBalance`, `OverTime` | Department Manager, HR Manager | `department_analysis.py`, `bivariate_analysis.py` | Explains structural workplace differences behind departmental turnover gaps. |

---

### Domain C: Workforce Demographics, Tenure & Career Level
| QID | Business Question | Mapped Dataset Columns | Primary Stakeholder(s) | Analysis Module | Expected Decision / Outcome |
|---|---|---|---|---|---|
| **BQ-07** | What is the `Age` distribution of the workforce, and which age brackets show the highest attrition rates? | `EmployeeID`, `Age`, `Attrition` | HR Manager, Management | `univariate_analysis.py`, `workforce_analysis.py` | Identifies early-career vs. mid-career vs. late-career retention risk. |
| **BQ-08** | How does attrition vary across `YearsAtCompany` cohorts (e.g., 0–1, 2–5, 6–10, 11–20, 20+ years)? | `YearsAtCompany`, `Attrition` | HR Manager, HR Analyst | `workforce_analysis.py`, `attrition_analysis.py` | Detects onboarding/early-tenure leakage vs. mid-tenure exit cliffs. |
| **BQ-09** | How does `Attrition` differ across `JobLevel` (1 through 5), and are entry-level (`JobLevel = 1`) employees leaving at higher rates? | `JobLevel`, `Attrition` | Management, HR Manager | `attrition_analysis.py`, `workforce_analysis.py` | Guides level-specific retention programs (e.g., junior onboarding vs. leadership retention). |
| **BQ-10** | How do `Age` and `YearsAtCompany` interact with `JobLevel` across departments? | `Age`, `YearsAtCompany`, `JobLevel`, `Department` | HR Analyst, Management | `multivariate_analysis.py`, `workforce_analysis.py` | Supports succession planning and talent pipeline health assessment. |

---

### Domain D: Compensation (`MonthlyIncome`) Analysis
| QID | Business Question | Mapped Dataset Columns | Primary Stakeholder(s) | Analysis Module | Expected Decision / Outcome |
|---|---|---|---|---|---|
| **BQ-11** | Is there a significant difference in `MonthlyIncome` between employees who left (`Attrition = Yes`) and those who stayed (`Attrition = No`)? | `MonthlyIncome`, `Attrition` | HR Manager, Management | `salary_analysis.py`, `bivariate_analysis.py` | Quantifies whether compensation level is a primary attrition driver. |
| **BQ-12** | How does `MonthlyIncome` compare between attrited and retained employees within the same `JobLevel` and `Department`? | `MonthlyIncome`, `JobLevel`, `Department`, `Attrition` | HR Manager, Department Manager | `salary_analysis.py`, `multivariate_analysis.py` | Uncovers localized pay inequities or compression hidden by company-wide averages. |
| **BQ-13** | Which income brackets experience the highest attrition rates, and does low pay disproportionately affect `JobLevel` 1–2? | `MonthlyIncome`, `JobLevel`, `Attrition` | HR Manager, Management | `salary_analysis.py` | Informs minimum pay-floor adjustments and entry-level compensation bands. |
| **BQ-14** | Are high performers (`PerformanceRating` 3–4) who receive below-median `MonthlyIncome` for their `JobLevel` exiting at higher rates? | `PerformanceRating`, `MonthlyIncome`, `JobLevel`, `Attrition` | HR Manager, Management | `salary_analysis.py`, `multivariate_analysis.py` | Identifies regrettable high-performer flight risk driven by under-compensation. |

---

### Domain E: Workload, Burnout & Commute (`OverTime`, `WorkLifeBalance`, `DistanceFromHome`)
| QID | Business Question | Mapped Dataset Columns | Primary Stakeholder(s) | Analysis Module | Expected Decision / Outcome |
|---|---|---|---|---|---|
| **BQ-15** | What percentage of employees work `OverTime = Yes`, and how much higher is their attrition rate compared to `OverTime = No`? | `OverTime`, `Attrition` | HR Manager, Department Manager | `overtime_analysis.py`, `bivariate_analysis.py` | Quantifies overtime-induced turnover lift across the workforce. |
| **BQ-16** | Which departments have the highest concentration of `OverTime = Yes`, and how does that align with departmental attrition? | `Department`, `OverTime`, `Attrition` | Department Manager, Management | `overtime_analysis.py`, `department_analysis.py` | Identifies teams needing headcount relief or workload redistribution. |
| **BQ-17** | How does `WorkLifeBalance` (1–4) relate to `Attrition`, and how severely does `OverTime = Yes` degrade `WorkLifeBalance`? | `WorkLifeBalance`, `OverTime`, `Attrition` | HR Manager, Department Manager | `overtime_analysis.py`, `satisfaction_analysis.py` | Supports overtime caps and wellness/flexibility interventions. |
| **BQ-18** | Does `DistanceFromHome` correlate with higher `Attrition` or lower `WorkLifeBalance`, especially when combined with `OverTime = Yes`? | `DistanceFromHome`, `WorkLifeBalance`, `OverTime`, `Attrition` | HR Manager, Management | `bivariate_analysis.py`, `multivariate_analysis.py` | Evaluates the business case for hybrid/remote work or commuter support for long-distance staff. |

---

### Domain F: Engagement & Satisfaction (`JobSatisfaction`)
| QID | Business Question | Mapped Dataset Columns | Primary Stakeholder(s) | Analysis Module | Expected Decision / Outcome |
|---|---|---|---|---|---|
| **BQ-19** | How is `JobSatisfaction` (1–5) distributed across the workforce, and what is the attrition rate at each satisfaction level? | `JobSatisfaction`, `Attrition` | HR Manager, HR Analyst | `satisfaction_analysis.py`, `univariate_analysis.py` | Quantifies the attrition penalty of low satisfaction scores (1–2). |
| **BQ-20** | Which departments and job levels report the lowest average `JobSatisfaction` scores? | `Department`, `JobLevel`, `JobSatisfaction` | HR Manager, Department Manager | `satisfaction_analysis.py`, `department_analysis.py` | Targets engagement surveys and manager coaching to low-morale units. |
| **BQ-21** | How strongly do `MonthlyIncome`, `OverTime`, `WorkLifeBalance`, and `PromotionLast5Years` explain differences in `JobSatisfaction`? | `JobSatisfaction`, `MonthlyIncome`, `OverTime`, `WorkLifeBalance`, `PromotionLast5Years` | HR Analyst, HR Manager | `correlation_analysis.py`, `satisfaction_analysis.py` | Clarifies which levers improve employee satisfaction alongside retention. |

---

### Domain G: Performance, Promotions & Training (`PerformanceRating`, `PromotionLast5Years`, `TrainingHoursLastYear`)
| QID | Business Question | Mapped Dataset Columns | Primary Stakeholder(s) | Analysis Module | Expected Decision / Outcome |
|---|---|---|---|---|---|
| **BQ-22** | What is the attrition rate across `PerformanceRating` levels (1–4), and is the organization losing top performers (`PerformanceRating` 3–4)? | `PerformanceRating`, `Attrition` | Management, HR Manager, Department Manager | `attrition_analysis.py`, `bivariate_analysis.py` | Separates regrettable high-performer turnover from low-performer exits. |
| **BQ-23** | Does receiving a promotion (`PromotionLast5Years = Yes` vs. `No`) reduce `Attrition`, particularly among tenured employees (`YearsAtCompany` ≥ 5)? | `PromotionLast5Years`, `YearsAtCompany`, `Attrition` | HR Manager, Department Manager | `promotion_analysis.py`, `multivariate_analysis.py` | Validates whether career stagnation drives mid-to-senior attrition. |
| **BQ-24** | Are high-performing, tenured employees (`PerformanceRating` 3–4, `YearsAtCompany` ≥ 5) being overlooked for promotions (`PromotionLast5Years = No`)? | `PerformanceRating`, `YearsAtCompany`, `PromotionLast5Years`, `Department`, `JobLevel` | HR Manager, Department Manager | `promotion_analysis.py` | Flags promotion equity gaps and succession risks by department. |
| **BQ-25** | How are `TrainingHoursLastYear` distributed by `Department` and `JobLevel`, and is higher training associated with lower `Attrition` or higher `PerformanceRating`? | `TrainingHoursLastYear`, `Department`, `JobLevel`, `PerformanceRating`, `Attrition` | HR Manager, Department Manager, HR Analyst | `bivariate_analysis.py`, `workforce_analysis.py` | Evaluates L&D allocation fairness and training retention ROI. |

---

### Domain H: Composite High-Risk Profile & Data Quality
| QID | Business Question | Mapped Dataset Columns | Primary Stakeholder(s) | Analysis Module | Expected Decision / Outcome |
|---|---|---|---|---|---|
| **BQ-26** | What combination of traits defines the highest-risk employee profile (e.g., `JobLevel` 1–2 + `OverTime = Yes` + low `JobSatisfaction` + `PromotionLast5Years = No`)? | `Attrition`, `Department`, `JobLevel`, `YearsAtCompany`, `MonthlyIncome`, `JobSatisfaction`, `WorkLifeBalance`, `OverTime`, `DistanceFromHome`, `PromotionLast5Years`, `PerformanceRating` | HR Analyst, HR Manager, Management | `multivariate_analysis.py` | Produces actionable risk personas for proactive retention outreach. |
| **BQ-27** | Are there any missing values, duplicate `EmployeeID`s, invalid categories, or extreme outliers across the 10,000 records? | All 14 columns (`EmployeeID` through `Attrition`) | HR Analyst | `backend/preprocessing/*` | Ensures analytical credibility before executive reporting. |

---

## 4. Column-to-Question Coverage Matrix
This matrix verifies that every column in `Employee_Attrition_DataSet.csv` is actively mapped to business questions:

| Dataset Column | Mapped Business Questions |
|---|---|
| `EmployeeID` | BQ-01, BQ-03, BQ-04, BQ-07, BQ-27 |
| `Age` | BQ-02, BQ-07, BQ-10, BQ-27 |
| `Department` | BQ-03, BQ-04, BQ-05, BQ-06, BQ-10, BQ-12, BQ-16, BQ-20, BQ-24, BQ-25, BQ-26, BQ-27 |
| `JobLevel` | BQ-02, BQ-05, BQ-09, BQ-10, BQ-12, BQ-13, BQ-14, BQ-20, BQ-24, BQ-25, BQ-26, BQ-27 |
| `YearsAtCompany` | BQ-02, BQ-08, BQ-10, BQ-23, BQ-24, BQ-26, BQ-27 |
| `MonthlyIncome` | BQ-02, BQ-06, BQ-11, BQ-12, BQ-13, BQ-14, BQ-21, BQ-26, BQ-27 |
| `JobSatisfaction` | BQ-02, BQ-06, BQ-19, BQ-20, BQ-21, BQ-26, BQ-27 |
| `WorkLifeBalance` | BQ-02, BQ-06, BQ-17, BQ-18, BQ-21, BQ-26, BQ-27 |
| `OverTime` | BQ-02, BQ-06, BQ-15, BQ-16, BQ-17, BQ-18, BQ-21, BQ-26, BQ-27 |
| `DistanceFromHome` | BQ-02, BQ-18, BQ-26, BQ-27 |
| `PromotionLast5Years` | BQ-02, BQ-21, BQ-23, BQ-24, BQ-26, BQ-27 |
| `PerformanceRating` | BQ-02, BQ-14, BQ-22, BQ-24, BQ-25, BQ-26, BQ-27 |
| `TrainingHoursLastYear` | BQ-02, BQ-25, BQ-27 |
| `Attrition` | BQ-01, BQ-02, BQ-04, BQ-05, BQ-07, BQ-08, BQ-09, BQ-11–BQ-19, BQ-22, BQ-23, BQ-25, BQ-26, BQ-27 |
