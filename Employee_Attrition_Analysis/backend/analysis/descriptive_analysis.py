"""Descriptive statistics and shared aggregation helpers for workforce EDA."""

from __future__ import annotations

from typing import Any, Sequence

import numpy as np
import pandas as pd

from backend.config.settings import ALL_NUMERIC_COLUMNS, CATEGORICAL_COLUMNS, TARGET_COLUMN


def safe_round(value: Any, decimals: int = 4) -> float | None:
    """Convert numeric scalars safely for JSON serialization."""
    if value is None or pd.isna(value):
        return None
    val = float(value)
    if np.isnan(val) or np.isinf(val):
        return None
    return round(val, decimals)


def summarize_attrition_by_group(
    df: pd.DataFrame,
    group_cols: str | Sequence[str],
    target_col: str = TARGET_COLUMN,
) -> list[dict[str, Any]]:
    """Compute headcount, attrition count, retention count, and attrition rate by group."""
    cols = [group_cols] if isinstance(group_cols, str) else list(group_cols)
    if any(c not in df.columns for c in cols) or target_col not in df.columns or df.empty:
        return []

    working = df[cols + [target_col]].copy()
    working["_attrition_flag"] = (working[target_col] == "Yes").astype(int)

    grouped = (
        working.groupby(cols, dropna=False, observed=False)
        .agg(
            total_employees=("_attrition_flag", "count"),
            attrition_count=("_attrition_flag", "sum"),
        )
        .reset_index()
    )
    grouped["retained_count"] = grouped["total_employees"] - grouped["attrition_count"]
    grouped["attrition_rate_pct"] = (
        (grouped["attrition_count"] / grouped["total_employees"]) * 100
    ).round(2)
    grouped = grouped.sort_values(by=["attrition_rate_pct", "total_employees"], ascending=[False, False])

    records: list[dict[str, Any]] = []
    for row in grouped.to_dict(orient="records"):
        clean_row: dict[str, Any] = {}
        for k, v in row.items():
            clean_row[k] = v.item() if hasattr(v, "item") else v
        records.append(clean_row)
    return records


def run_descriptive_analysis(df: pd.DataFrame) -> dict[str, Any]:
    """Calculate comprehensive descriptive statistics for numeric and categorical columns."""
    numeric_cols = [c for c in ALL_NUMERIC_COLUMNS if c in df.columns]
    categorical_cols = [c for c in CATEGORICAL_COLUMNS if c in df.columns]

    numeric_summary: dict[str, dict[str, Any]] = {}
    for col in numeric_cols:
        series = pd.to_numeric(df[col], errors="coerce").dropna()
        if series.empty:
            continue
        q1 = float(series.quantile(0.25))
        q3 = float(series.quantile(0.75))
        mode_vals = series.mode()
        numeric_summary[col] = {
            "count": int(series.count()),
            "mean": safe_round(series.mean(), 2),
            "median": safe_round(series.median(), 2),
            "mode": safe_round(mode_vals.iloc[0], 2) if not mode_vals.empty else None,
            "std": safe_round(series.std(ddof=1), 2),
            "variance": safe_round(series.var(ddof=1), 2),
            "min": safe_round(series.min(), 2),
            "q1": safe_round(q1, 2),
            "q3": safe_round(q3, 2),
            "iqr": safe_round(q3 - q1, 2),
            "max": safe_round(series.max(), 2),
            "skewness": safe_round(series.skew(), 4),
            "kurtosis": safe_round(series.kurtosis(), 4),
        }

    categorical_summary: dict[str, dict[str, Any]] = {}
    for col in categorical_cols:
        series = df[col].dropna().astype(str)
        if series.empty:
            continue
        counts = series.value_counts()
        top_category = str(counts.index[0])
        categorical_summary[col] = {
            "count": int(series.count()),
            "unique_count": int(series.nunique()),
            "top_category": top_category,
            "top_frequency": int(counts.iloc[0]),
            "top_pct": round((int(counts.iloc[0]) / len(series)) * 100, 2),
            "frequencies": {str(k): int(v) for k, v in counts.items()},
        }

    return {
        "total_records": int(len(df)),
        "numeric_summary": numeric_summary,
        "categorical_summary": categorical_summary,
    }
