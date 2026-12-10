"""Compensation equity, income band attrition, and high-performer pay gap analysis."""

from __future__ import annotations

from typing import Any

import pandas as pd

from backend.analysis.descriptive_analysis import safe_round, summarize_attrition_by_group


def run_salary_analysis(df: pd.DataFrame) -> dict[str, Any]:
    """Analyze MonthlyIncome vs. Attrition across job levels, departments, and performance."""
    if "MonthlyIncome" not in df.columns or df.empty:
        return {}

    overall_by_attrition = (
        df.groupby("Attrition", observed=False)["MonthlyIncome"]
        .agg(["count", "mean", "median", "std", "min", "max"])
        .reset_index()
    )
    for col in ("mean", "median", "std", "min", "max"):
        overall_by_attrition[col] = overall_by_attrition[col].apply(lambda v: safe_round(v, 2))

    by_job_level_attrition = (
        df.groupby(["JobLevel", "Attrition"], observed=False)["MonthlyIncome"]
        .agg(["count", "mean", "median"])
        .reset_index()
    )
    by_job_level_attrition["mean"] = by_job_level_attrition["mean"].apply(lambda v: safe_round(v, 2))
    by_job_level_attrition["median"] = by_job_level_attrition["median"].apply(lambda v: safe_round(v, 2))

    high_perf_underpaid_summary: dict[str, Any] = {}
    if {"PerformanceRating", "JobLevel", "MonthlyIncome", "Attrition"}.issubset(df.columns):
        level_medians = df.groupby("JobLevel")["MonthlyIncome"].transform("median")
        high_perf = df[df["PerformanceRating"] >= 3].copy()
        high_perf["PayPosition"] = "At or Above Level Median"
        high_perf.loc[
            high_perf["MonthlyIncome"] < level_medians.loc[high_perf.index], "PayPosition"
        ] = "Below Level Median"
        high_perf_underpaid_summary = {
            "high_performers_by_pay_position": summarize_attrition_by_group(high_perf, "PayPosition")
        }

    return {
        "income_by_attrition": overall_by_attrition.to_dict(orient="records"),
        "income_by_job_level_and_attrition": by_job_level_attrition.to_dict(orient="records"),
        "attrition_by_income_band": (
            summarize_attrition_by_group(df, "IncomeBand") if "IncomeBand" in df.columns else []
        ),
        "attrition_by_job_level_and_income_band": (
            summarize_attrition_by_group(df, ["JobLevel", "IncomeBand"])
            if "IncomeBand" in df.columns
            else []
        ),
        **high_perf_underpaid_summary,
    }
