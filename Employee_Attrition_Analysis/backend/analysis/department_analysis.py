"""Department-level workforce metrics, attrition hotspots, and workplace comparisons."""

from __future__ import annotations

from typing import Any

import pandas as pd

from backend.analysis.descriptive_analysis import safe_round, summarize_attrition_by_group


def run_department_analysis(df: pd.DataFrame) -> dict[str, Any]:
    """Compare headcount, attrition, compensation, overtime, and satisfaction by department."""
    if "Department" not in df.columns or df.empty:
        return {"department_summary": [], "department_by_job_level": []}

    working = df.copy()
    working["_attr_flag"] = (working["Attrition"] == "Yes").astype(int)
    working["_ot_flag"] = (working["OverTime"] == "Yes").astype(int)
    working["_promo_flag"] = (working["PromotionLast5Years"] == "Yes").astype(int)

    grouped = (
        working.groupby("Department", observed=False)
        .agg(
            headcount=("Department", "count"),
            attrition_count=("_attr_flag", "sum"),
            avg_monthly_income=("MonthlyIncome", "mean"),
            median_monthly_income=("MonthlyIncome", "median"),
            avg_job_satisfaction=("JobSatisfaction", "mean"),
            avg_work_life_balance=("WorkLifeBalance", "mean"),
            overtime_rate_pct=("_ot_flag", lambda s: s.mean() * 100),
            promotion_rate_pct=("_promo_flag", lambda s: s.mean() * 100),
            avg_years_at_company=("YearsAtCompany", "mean"),
            avg_training_hours=("TrainingHoursLastYear", "mean"),
        )
        .reset_index()
    )
    grouped["attrition_rate_pct"] = ((grouped["attrition_count"] / grouped["headcount"]) * 100).round(2)
    grouped["headcount_share_pct"] = ((grouped["headcount"] / len(working)) * 100).round(2)

    numeric_cols = [
        "avg_monthly_income",
        "median_monthly_income",
        "avg_job_satisfaction",
        "avg_work_life_balance",
        "overtime_rate_pct",
        "promotion_rate_pct",
        "avg_years_at_company",
        "avg_training_hours",
    ]
    for col in numeric_cols:
        grouped[col] = grouped[col].apply(lambda v: safe_round(v, 2))

    grouped = grouped.sort_values(by="attrition_rate_pct", ascending=False)

    return {
        "department_summary": grouped.to_dict(orient="records"),
        "department_by_job_level": summarize_attrition_by_group(df, ["Department", "JobLevel"]),
    }
