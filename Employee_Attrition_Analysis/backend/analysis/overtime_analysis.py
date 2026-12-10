"""Overtime workload, burnout, and commute distance attrition analysis."""

from __future__ import annotations

from typing import Any

import pandas as pd

from backend.analysis.descriptive_analysis import safe_round, summarize_attrition_by_group


def run_overtime_analysis(df: pd.DataFrame) -> dict[str, Any]:
    """Measure OverTime prevalence, WorkLifeBalance degradation, and commute interaction."""
    if "OverTime" not in df.columns or df.empty:
        return {}

    ot_vs_wlb = (
        df.groupby("OverTime", observed=False)
        .agg(
            headcount=("OverTime", "count"),
            avg_work_life_balance=("WorkLifeBalance", "mean"),
            avg_job_satisfaction=("JobSatisfaction", "mean"),
            avg_distance_from_home=("DistanceFromHome", "mean"),
        )
        .reset_index()
    )
    for col in ("avg_work_life_balance", "avg_job_satisfaction", "avg_distance_from_home"):
        ot_vs_wlb[col] = ot_vs_wlb[col].apply(lambda v: safe_round(v, 2))

    return {
        "by_overtime": summarize_attrition_by_group(df, "OverTime"),
        "overtime_by_department": summarize_attrition_by_group(df, ["Department", "OverTime"]),
        "overtime_by_work_life_balance": summarize_attrition_by_group(
            df, ["OverTime", "WorkLifeBalance"]
        ),
        "overtime_by_commute_band": (
            summarize_attrition_by_group(df, ["OverTime", "CommuteBand"])
            if "CommuteBand" in df.columns
            else []
        ),
        "overtime_wellbeing_summary": ot_vs_wlb.to_dict(orient="records"),
    }
