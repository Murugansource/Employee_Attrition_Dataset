"""Workforce demographics, tenure structure, and organizational composition analysis."""

from __future__ import annotations

from typing import Any

import pandas as pd

from backend.analysis.descriptive_analysis import safe_round, summarize_attrition_by_group


def run_workforce_analysis(df: pd.DataFrame) -> dict[str, Any]:
    """Profile workforce age, tenure, job level, commute, and departmental composition."""
    if df.empty:
        return {}

    dept_composition = (
        df.groupby("Department", observed=False)
        .agg(
            headcount=("Department", "count"),
            avg_age=("Age", "mean"),
            avg_years_at_company=("YearsAtCompany", "mean"),
            avg_job_level=("JobLevel", "mean"),
            avg_distance_from_home=("DistanceFromHome", "mean"),
        )
        .reset_index()
    )
    dept_composition["share_pct"] = ((dept_composition["headcount"] / len(df)) * 100).round(2)
    for col in ("avg_age", "avg_years_at_company", "avg_job_level", "avg_distance_from_home"):
        dept_composition[col] = dept_composition[col].apply(lambda v: safe_round(v, 2))

    return {
        "total_headcount": int(len(df)),
        "department_composition": dept_composition.to_dict(orient="records"),
        "by_age_group": summarize_attrition_by_group(df, "AgeGroup") if "AgeGroup" in df.columns else [],
        "by_tenure_group": (
            summarize_attrition_by_group(df, "TenureGroup") if "TenureGroup" in df.columns else []
        ),
        "by_job_level": summarize_attrition_by_group(df, "JobLevel"),
        "by_commute_band": (
            summarize_attrition_by_group(df, "CommuteBand") if "CommuteBand" in df.columns else []
        ),
    }
