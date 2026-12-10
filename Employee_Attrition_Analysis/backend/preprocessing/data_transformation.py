"""Feature engineering and analytical cohort transformations for analysis-ready data."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from backend.config.settings import ANALYSIS_READY_FILE, get_logger
from backend.preprocessing.data_loading import save_dataset

logger = get_logger(__name__)


def add_analytical_features(df: pd.DataFrame) -> pd.DataFrame:
    """Create standardized cohorts and binary indicator columns without altering raw fields."""
    transformed = df.copy()

    if "Attrition" in transformed.columns:
        transformed["AttritionFlag"] = (transformed["Attrition"] == "Yes").astype("int64")

    if "OverTime" in transformed.columns:
        transformed["OverTimeFlag"] = (transformed["OverTime"] == "Yes").astype("int64")

    if "PromotionLast5Years" in transformed.columns:
        transformed["PromotionFlag"] = (transformed["PromotionLast5Years"] == "Yes").astype("int64")

    if "PerformanceRating" in transformed.columns:
        transformed["HighPerformerFlag"] = (transformed["PerformanceRating"] >= 3).astype("int64")

    if "Age" in transformed.columns:
        transformed["AgeGroup"] = pd.cut(
            transformed["Age"],
            bins=[0, 29, 39, 49, 120],
            labels=["18-29", "30-39", "40-49", "50+"],
            include_lowest=True,
        ).astype(str)

    if "YearsAtCompany" in transformed.columns:
        transformed["TenureGroup"] = pd.cut(
            transformed["YearsAtCompany"],
            bins=[-1, 1, 5, 10, 20, 100],
            labels=["0-1 yrs", "2-5 yrs", "6-10 yrs", "11-20 yrs", "21+ yrs"],
        ).astype(str)

    if "MonthlyIncome" in transformed.columns:
        if transformed["MonthlyIncome"].nunique(dropna=True) >= 4:
            transformed["IncomeBand"] = pd.qcut(
                transformed["MonthlyIncome"],
                q=4,
                labels=["Q1 (Lowest)", "Q2 (Lower-Mid)", "Q3 (Upper-Mid)", "Q4 (Highest)"],
                duplicates="drop",
            ).astype(str)
        else:
            transformed["IncomeBand"] = "Single Band"

    if "DistanceFromHome" in transformed.columns:
        transformed["CommuteBand"] = pd.cut(
            transformed["DistanceFromHome"],
            bins=[-1, 10, 25, 1000],
            labels=["Near (<=10)", "Moderate (11-25)", "Far (26+)"],
        ).astype(str)

    if "TrainingHoursLastYear" in transformed.columns:
        transformed["TrainingTier"] = pd.cut(
            transformed["TrainingHoursLastYear"],
            bins=[-1, 19, 40, 10000],
            labels=["Low (<20h)", "Moderate (20-40h)", "High (>40h)"],
        ).astype(str)

    return transformed


def build_analysis_ready_dataset(
    cleaned_df: pd.DataFrame,
    export_csv: bool = True,
    output_path: str | Path = ANALYSIS_READY_FILE,
) -> pd.DataFrame:
    """Produce and optionally export the enriched analysis-ready dataset."""
    analysis_df = add_analytical_features(cleaned_df)
    if export_csv:
        save_dataset(analysis_df, output_path)
    logger.info("Analysis-ready dataset generated with %d columns.", analysis_df.shape[1])
    return analysis_df
