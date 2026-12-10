"""Outlier detection using IQR and Z-score methods on numeric attributes."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from backend.config.settings import CONTINUOUS_NUMERIC_COLUMNS


def detect_outliers_iqr(
    series: pd.Series,
    multiplier: float = 1.5,
) -> dict[str, Any]:
    """Compute IQR fences and outlier counts for a numeric Series."""
    clean = pd.to_numeric(series, errors="coerce").dropna()
    if clean.empty:
        return {
            "count": 0,
            "pct": 0.0,
            "q1": None,
            "q3": None,
            "iqr": None,
            "lower_bound": None,
            "upper_bound": None,
        }

    q1 = float(clean.quantile(0.25))
    q3 = float(clean.quantile(0.75))
    iqr = q3 - q1
    lower = q1 - multiplier * iqr
    upper = q3 + multiplier * iqr
    outlier_mask = (clean < lower) | (clean > upper)
    count = int(outlier_mask.sum())

    return {
        "count": count,
        "pct": round((count / len(clean)) * 100, 4),
        "q1": round(q1, 4),
        "q3": round(q3, 4),
        "iqr": round(iqr, 4),
        "lower_bound": round(lower, 4),
        "upper_bound": round(upper, 4),
        "min_observed": round(float(clean.min()), 4),
        "max_observed": round(float(clean.max()), 4),
    }


def detect_outliers_zscore(
    series: pd.Series,
    threshold: float = 3.0,
) -> dict[str, Any]:
    """Count observations exceeding |z| > threshold."""
    clean = pd.to_numeric(series, errors="coerce").dropna()
    if len(clean) < 2:
        return {"count": 0, "pct": 0.0, "threshold": threshold}

    std = float(clean.std(ddof=0))
    if std == 0.0:
        return {"count": 0, "pct": 0.0, "threshold": threshold}

    z_scores = np.abs((clean - float(clean.mean())) / std)
    count = int((z_scores > threshold).sum())
    return {
        "count": count,
        "pct": round((count / len(clean)) * 100, 4),
        "threshold": threshold,
    }


def analyze_outliers(
    df: pd.DataFrame,
    columns: list[str] | None = None,
) -> dict[str, Any]:
    """Run IQR and Z-score outlier diagnostics across numeric columns."""
    target_cols = columns or [c for c in CONTINUOUS_NUMERIC_COLUMNS if c in df.columns]
    report: dict[str, Any] = {}
    for col in target_cols:
        report[col] = {
            "iqr": detect_outliers_iqr(df[col]),
            "zscore": detect_outliers_zscore(df[col]),
        }
    return report


def cap_outliers_iqr(
    df: pd.DataFrame,
    columns: list[str] | None = None,
    multiplier: float = 1.5,
) -> tuple[pd.DataFrame, dict[str, int]]:
    """Optionally winsorize outliers to IQR bounds while preserving valid domain values."""
    capped = df.copy()
    target_cols = columns or [c for c in CONTINUOUS_NUMERIC_COLUMNS if c in capped.columns]
    capped_counts: dict[str, int] = {}

    for col in target_cols:
        stats = detect_outliers_iqr(capped[col], multiplier=multiplier)
        if stats["count"] > 0 and stats["lower_bound"] is not None:
            lower = stats["lower_bound"]
            upper = stats["upper_bound"]
            numeric_col = pd.to_numeric(capped[col], errors="coerce")
            mask = (numeric_col < lower) | (numeric_col > upper)
            capped.loc[mask, col] = numeric_col[mask].clip(lower=lower, upper=upper)
            capped_counts[col] = int(mask.sum())

    return capped, capped_counts
