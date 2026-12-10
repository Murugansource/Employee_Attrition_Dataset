"""Univariate exploratory data analysis for numeric, ordinal, and categorical columns."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from backend.config.settings import CATEGORICAL_COLUMNS, CONTINUOUS_NUMERIC_COLUMNS, ORDINAL_COLUMNS
from backend.analysis.descriptive_analysis import safe_round


def _categorical_distribution(series: pd.Series) -> dict[str, Any]:
    """Compute counts and percentage shares for a discrete/categorical variable."""
    clean = series.dropna()
    total = len(clean)
    if total == 0:
        return {"total": 0, "distribution": []}

    counts = clean.value_counts().sort_index()
    distribution = [
        {
            "category": val.item() if hasattr(val, "item") else str(val),
            "count": int(cnt),
            "percentage": round((int(cnt) / total) * 100, 2),
        }
        for val, cnt in counts.items()
    ]
    return {"total": int(total), "distribution": distribution}


def _numeric_distribution(series: pd.Series, bins: int = 10) -> dict[str, Any]:
    """Compute histogram bins and decile/percentile profile for a continuous column."""
    clean = pd.to_numeric(series, errors="coerce").dropna()
    if clean.empty:
        return {"total": 0, "bins": [], "percentiles": {}}

    hist_counts, bin_edges = np.histogram(clean, bins=min(bins, max(1, clean.nunique())))
    bin_list = [
        {
            "range_start": safe_round(bin_edges[i], 2),
            "range_end": safe_round(bin_edges[i + 1], 2),
            "count": int(hist_counts[i]),
            "percentage": round((int(hist_counts[i]) / len(clean)) * 100, 2),
        }
        for i in range(len(hist_counts))
    ]

    percentiles = {
        f"p{p}": safe_round(clean.quantile(p / 100.0), 2)
        for p in (5, 10, 25, 50, 75, 90, 95)
    }
    return {
        "total": int(len(clean)),
        "bins": bin_list,
        "percentiles": percentiles,
    }


def run_univariate_analysis(df: pd.DataFrame) -> dict[str, Any]:
    """Execute univariate analysis across all numeric, ordinal, and categorical columns."""
    continuous_results: dict[str, Any] = {}
    for col in CONTINUOUS_NUMERIC_COLUMNS:
        if col in df.columns:
            continuous_results[col] = _numeric_distribution(df[col])

    ordinal_results: dict[str, Any] = {}
    for col in ORDINAL_COLUMNS:
        if col in df.columns:
            ordinal_results[col] = _categorical_distribution(df[col])

    categorical_results: dict[str, Any] = {}
    for col in CATEGORICAL_COLUMNS:
        if col in df.columns:
            categorical_results[col] = _categorical_distribution(df[col])

    return {
        "continuous": continuous_results,
        "ordinal": ordinal_results,
        "categorical": categorical_results,
    }
