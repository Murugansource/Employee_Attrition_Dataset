"""Job satisfaction, work-life balance, and engagement driver analysis."""

from __future__ import annotations

from typing import Any

import pandas as pd

from backend.analysis.descriptive_analysis import safe_round, summarize_attrition_by_group


def run_satisfaction_analysis(df: pd.DataFrame) -> dict[str, Any]:
    """Analyze JobSatisfaction and WorkLifeBalance patterns against Attrition and workplace factors."""
    if df.empty:
        return {}

    dept_level_sat = (
        df.groupby(["Department", "JobLevel"], observed=False)
        .agg(
            headcount=("JobSatisfaction", "count"),
            avg_job_satisfaction=("JobSatisfaction", "mean"),
            avg_work_life_balance=("WorkLifeBalance", "mean"),
        )
        .reset_index()
    )
    dept_level_sat["avg_job_satisfaction"] = dept_level_sat["avg_job_satisfaction"].apply(
        lambda v: safe_round(v, 2)
    )
    dept_level_sat["avg_work_life_balance"] = dept_level_sat["avg_work_life_balance"].apply(
        lambda v: safe_round(v, 2)
    )

    sat_drivers = (
        df.groupby("JobSatisfaction", observed=False)
        .agg(
            headcount=("JobSatisfaction", "count"),
            avg_monthly_income=("MonthlyIncome", "mean"),
            avg_work_life_balance=("WorkLifeBalance", "mean"),
            overtime_rate_pct=("OverTime", lambda s: (s == "Yes").mean() * 100),
            promotion_rate_pct=("PromotionLast5Years", lambda s: (s == "Yes").mean() * 100),
        )
        .reset_index()
    )
    for col in ("avg_monthly_income", "avg_work_life_balance", "overtime_rate_pct", "promotion_rate_pct"):
        sat_drivers[col] = sat_drivers[col].apply(lambda v: safe_round(v, 2))

    return {
        "by_job_satisfaction": summarize_attrition_by_group(df, "JobSatisfaction"),
        "by_work_life_balance": summarize_attrition_by_group(df, "WorkLifeBalance"),
        "department_job_level_satisfaction": dept_level_sat.to_dict(orient="records"),
        "satisfaction_driver_profiles": sat_drivers.to_dict(orient="records"),
    }
