"""Career progression, promotion stagnation, and training ROI analysis."""

from __future__ import annotations

from typing import Any

import pandas as pd

from backend.analysis.descriptive_analysis import safe_round, summarize_attrition_by_group


def run_promotion_analysis(df: pd.DataFrame) -> dict[str, Any]:
    """Analyze PromotionLast5Years, tenured high-performer bottlenecks, and training hours."""
    if df.empty:
        return {}

    tenured = df[df["YearsAtCompany"] >= 5] if "YearsAtCompany" in df.columns else df

    high_perf_tenured = tenured[tenured["PerformanceRating"] >= 3] if not tenured.empty else tenured
    promotion_gap_by_dept = []
    if not high_perf_tenured.empty:
        gap = (
            high_perf_tenured.groupby("Department", observed=False)
            .agg(
                eligible_tenured_high_performers=("EmployeeID", "count"),
                not_promoted_count=("PromotionLast5Years", lambda s: int((s == "No").sum())),
                not_promoted_attrition_count=(
                    "Attrition",
                    lambda s: int(
                        ((s == "Yes") & (high_perf_tenured.loc[s.index, "PromotionLast5Years"] == "No")).sum()
                    ),
                ),
            )
            .reset_index()
        )
        gap["not_promoted_pct"] = (
            (gap["not_promoted_count"] / gap["eligible_tenured_high_performers"]) * 100
        ).round(2)
        promotion_gap_by_dept = gap.to_dict(orient="records")

    training_by_dept_level = (
        df.groupby(["Department", "JobLevel"], observed=False)["TrainingHoursLastYear"]
        .agg(["count", "mean", "median"])
        .reset_index()
    )
    training_by_dept_level["mean"] = training_by_dept_level["mean"].apply(lambda v: safe_round(v, 2))
    training_by_dept_level["median"] = training_by_dept_level["median"].apply(lambda v: safe_round(v, 2))

    return {
        "by_promotion_last_5_years": summarize_attrition_by_group(df, "PromotionLast5Years"),
        "tenured_by_promotion": summarize_attrition_by_group(tenured, "PromotionLast5Years"),
        "tenured_high_performer_promotion_gaps": promotion_gap_by_dept,
        "by_training_tier": (
            summarize_attrition_by_group(df, "TrainingTier") if "TrainingTier" in df.columns else []
        ),
        "training_by_department_and_level": training_by_dept_level.to_dict(orient="records"),
    }
