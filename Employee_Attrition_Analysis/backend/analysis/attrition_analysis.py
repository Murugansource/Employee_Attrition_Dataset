"""Overall and segmented employee attrition baseline analysis."""

from __future__ import annotations

from typing import Any

import pandas as pd

from backend.analysis.descriptive_analysis import summarize_attrition_by_group
from backend.config.settings import TARGET_COLUMN


def run_attrition_analysis(df: pd.DataFrame) -> dict[str, Any]:
    """Analyze overall attrition rate and breakdowns across key workforce segments."""
    if TARGET_COLUMN not in df.columns or df.empty:
        return {"total_employees": 0, "attrition_count": 0, "attrition_rate_pct": 0.0}

    total = len(df)
    attrited = int((df[TARGET_COLUMN] == "Yes").sum())
    retained = total - attrited
    rate = round((attrited / total) * 100, 2) if total > 0 else 0.0

    result: dict[str, Any] = {
        "overall": {
            "total_employees": int(total),
            "attrition_count": attrited,
            "retained_count": retained,
            "attrition_rate_pct": rate,
            "retention_rate_pct": round(100.0 - rate, 2),
        },
        "by_department": summarize_attrition_by_group(df, "Department"),
        "by_job_level": summarize_attrition_by_group(df, "JobLevel"),
        "by_overtime": summarize_attrition_by_group(df, "OverTime"),
        "by_promotion_last_5_years": summarize_attrition_by_group(df, "PromotionLast5Years"),
        "by_performance_rating": summarize_attrition_by_group(df, "PerformanceRating"),
        "by_job_satisfaction": summarize_attrition_by_group(df, "JobSatisfaction"),
        "by_work_life_balance": summarize_attrition_by_group(df, "WorkLifeBalance"),
    }

    for cohort_col in ("AgeGroup", "TenureGroup", "IncomeBand", "CommuteBand", "TrainingTier"):
        if cohort_col in df.columns:
            result[f"by_{cohort_col.lower()}"] = summarize_attrition_by_group(df, cohort_col)

    if "PerformanceRating" in df.columns:
        high_perf = df[df["PerformanceRating"] >= 3]
        std_perf = df[df["PerformanceRating"] < 3]
        result["regrettable_attrition_summary"] = {
            "high_performer_count": int(len(high_perf)),
            "high_performer_attrition_count": int((high_perf[TARGET_COLUMN] == "Yes").sum()),
            "high_performer_attrition_rate_pct": round(
                ((high_perf[TARGET_COLUMN] == "Yes").mean() * 100), 2
            )
            if not high_perf.empty
            else 0.0,
            "standard_performer_count": int(len(std_perf)),
            "standard_performer_attrition_count": int((std_perf[TARGET_COLUMN] == "Yes").sum()),
            "standard_performer_attrition_rate_pct": round(
                ((std_perf[TARGET_COLUMN] == "Yes").mean() * 100), 2
            )
            if not std_perf.empty
            else 0.0,
        }

    return result
