"""End-to-end data cleaning pipeline and data quality report generation."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

from backend.config.settings import (
    CLEANED_DATA_FILE,
    DATA_QUALITY_REPORT_FILE,
    INTEGER_COLUMNS,
    get_logger,
)
from backend.preprocessing.data_loading import save_dataset
from backend.preprocessing.duplicate_check import check_duplicates, remove_duplicates
from backend.preprocessing.inconsistent_values import detect_inconsistent_values, standardize_values
from backend.preprocessing.missing_values import detect_missing_values, handle_missing_values
from backend.preprocessing.outlier_detection import analyze_outliers

logger = get_logger(__name__)


def build_data_quality_report(
    raw_df: pd.DataFrame,
    cleaned_df: pd.DataFrame,
    outlier_summary: dict[str, Any],
) -> pd.DataFrame:
    """Build a per-column data quality audit table comparing raw vs. cleaned states."""
    rows: list[dict[str, Any]] = []
    raw_dups = check_duplicates(raw_df)
    cleaned_dups = check_duplicates(cleaned_df)

    for col in cleaned_df.columns:
        raw_series = raw_df[col] if col in raw_df.columns else pd.Series(dtype="object")
        clean_series = cleaned_df[col]
        iqr_info = outlier_summary.get(col, {}).get("iqr", {})
        z_info = outlier_summary.get(col, {}).get("zscore", {})

        rows.append(
            {
                "column": col,
                "raw_dtype": str(raw_series.dtype) if col in raw_df.columns else "N/A",
                "cleaned_dtype": str(clean_series.dtype),
                "raw_row_count": int(len(raw_df)),
                "cleaned_row_count": int(len(cleaned_df)),
                "raw_missing_count": int(raw_series.isna().sum()) if col in raw_df.columns else 0,
                "cleaned_missing_count": int(clean_series.isna().sum()),
                "unique_values": int(clean_series.nunique(dropna=True)),
                "iqr_outlier_count": int(iqr_info.get("count", 0)),
                "zscore_outlier_count": int(z_info.get("count", 0)),
                "raw_exact_duplicates": raw_dups["exact_duplicate_rows"],
                "cleaned_exact_duplicates": cleaned_dups["exact_duplicate_rows"],
            }
        )

    return pd.DataFrame(rows)


def _cast_integer_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Cast integer-domain columns cleanly after missing values are handled."""
    casted = df.copy()
    for col in INTEGER_COLUMNS:
        if col in casted.columns and casted[col].isna().sum() == 0:
            casted[col] = casted[col].round().astype("int64")
    if "DistanceFromHome" in casted.columns:
        casted["DistanceFromHome"] = pd.to_numeric(casted["DistanceFromHome"], errors="coerce").round(2)
    return casted


def clean_dataset(
    raw_df: pd.DataFrame,
    export_cleaned: bool = True,
    cleaned_path: str | Path = CLEANED_DATA_FILE,
    quality_report_path: str | Path = DATA_QUALITY_REPORT_FILE,
) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    """Run standardization, deduplication, missing-value handling, and outlier diagnostics."""
    logger.info("Starting data cleaning pipeline on %d rows...", len(raw_df))

    raw_missing = detect_missing_values(raw_df)
    raw_duplicates = check_duplicates(raw_df)
    raw_inconsistencies = detect_inconsistent_values(raw_df)

    step1_df, std_summary = standardize_values(raw_df)
    step2_df, dup_summary = remove_duplicates(step1_df)
    step3_df, missing_summary = handle_missing_values(step2_df)
    cleaned_df = _cast_integer_columns(step3_df)

    outlier_summary = analyze_outliers(cleaned_df)
    quality_report_df = build_data_quality_report(raw_df, cleaned_df, outlier_summary)

    if export_cleaned:
        save_dataset(cleaned_df, cleaned_path)
        save_dataset(quality_report_df, quality_report_path)

    cleaning_audit = {
        "raw_shape": list(raw_df.shape),
        "cleaned_shape": list(cleaned_df.shape),
        "raw_missing": raw_missing,
        "raw_duplicates": raw_duplicates,
        "raw_inconsistencies": raw_inconsistencies,
        "standardization": std_summary,
        "deduplication": dup_summary,
        "missing_handling": missing_summary,
        "outliers": outlier_summary,
    }
    logger.info(
        "Data cleaning complete. Final shape: %d rows x %d cols.",
        cleaned_df.shape[0],
        cleaned_df.shape[1],
    )
    return cleaned_df, quality_report_df, cleaning_audit
