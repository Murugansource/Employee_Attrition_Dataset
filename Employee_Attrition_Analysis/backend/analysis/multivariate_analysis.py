"""Multivariate exploratory analysis examining interaction effects on attrition."""

from __future__ import annotations

from typing import Any

import pandas as pd

from backend.analysis.descriptive_analysis import safe_round, summarize_attrition_by_group


def _department_joblevel_income_matrix(df: pd.DataFrame) -> list[dict[str, Any]]:
    """Compare average MonthlyIncome and attrition rates across Department x JobLevel."""
    required = {"Department", "JobLevel", "MonthlyIncome", "Attrition"}
    if not required.issubset(df.columns) or df.empty:
        return []

    working = df.copy()
    working["_attr_flag"] = (working["Attrition"] == "Yes").astype(int)
    grouped = (
        working.groupby(["Department", "JobLevel", "Attrition"], observed=False)
        .agg(
            employee_count=("MonthlyIncome", "count"),
            mean_monthly_income=("MonthlyIncome", "mean"),
            median_monthly_income=("MonthlyIncome", "median"),
        )
        .reset_index()
    )
    grouped["mean_monthly_income"] = grouped["mean_monthly_income"].round(2)
    grouped["median_monthly_income"] = grouped["median_monthly_income"].round(2)
    return grouped.to_dict(orient="records")


def _high_risk_segment_profiles(df: pd.DataFrame, min_group_size: int = 20) -> list[dict[str, Any]]:
    """Identify composite employee cohorts with the highest attrition rates (BQ-26)."""
    required = {"JobLevel", "OverTime", "JobSatisfaction", "PromotionLast5Years", "Attrition"}
    if not required.issubset(df.columns) or df.empty:
        return []

    working = df.copy()
    working["JobLevelBand"] = working["JobLevel"].apply(
        lambda lvl: "Junior (1-2)" if lvl <= 2 else ("Mid (3)" if lvl == 3 else "Senior (4-5)")
    )
    working["SatisfactionBand"] = working["JobSatisfaction"].apply(
        lambda sat: "Low (1-2)" if sat <= 2 else ("Moderate (3)" if sat == 3 else "High (4-5)")
    )
    segments = summarize_attrition_by_group(
        working,
        ["JobLevelBand", "OverTime", "SatisfactionBand", "PromotionLast5Years"],
    )
    filtered = [s for s in segments if s["total_employees"] >= min_group_size]
    return filtered[:15]


def run_multivariate_analysis(df: pd.DataFrame) -> dict[str, Any]:
    """Analyze multi-factor combinations driving attrition across workforce cohorts."""
    results: dict[str, Any] = {
        "department_by_job_level": summarize_attrition_by_group(df, ["Department", "JobLevel"]),
        "overtime_by_work_life_balance": summarize_attrition_by_group(df, ["OverTime", "WorkLifeBalance"]),
        "overtime_by_department": summarize_attrition_by_group(df, ["Department", "OverTime"]),
        "overtime_by_commute_band": summarize_attrition_by_group(df, ["OverTime", "CommuteBand"]),
        "performance_by_promotion": summarize_attrition_by_group(
            df, ["PerformanceRating", "PromotionLast5Years"]
        ),
        "department_job_level_income_vs_attrition": _department_joblevel_income_matrix(df),
        "top_high_risk_profiles": _high_risk_segment_profiles(df),
    }

    if {"TenureGroup", "PromotionLast5Years", "PerformanceRating", "Attrition"}.issubset(df.columns):
        tenured = df[df["YearsAtCompany"] >= 5] if "YearsAtCompany" in df.columns else df
        results["tenured_performance_by_promotion"] = summarize_attrition_by_group(
            tenured, ["PerformanceRating", "PromotionLast5Years"]
        )

    if {"Department", "Age", "YearsAtCompany", "JobLevel"}.issubset(df.columns):
        pipeline = (
            df.groupby(["Department", "JobLevel"], observed=False)
            .agg(
                headcount=("JobLevel", "count"),
                avg_age=("Age", "mean"),
                avg_tenure=("YearsAtCompany", "mean"),
            )
            .reset_index()
        )
        pipeline["avg_age"] = pipeline["avg_age"].apply(lambda v: safe_round(v, 2))
        pipeline["avg_tenure"] = pipeline["avg_tenure"].apply(lambda v: safe_round(v, 2))
        results["department_joblevel_age_tenure"] = pipeline.to_dict(orient="records")

    return results
