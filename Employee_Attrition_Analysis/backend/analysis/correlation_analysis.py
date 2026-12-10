"""Correlation and feature association analysis against employee attrition."""

from __future__ import annotations

from typing import Any

import pandas as pd
from scipy import stats

from backend.analysis.descriptive_analysis import safe_round
from backend.config.settings import ALL_NUMERIC_COLUMNS, BINARY_YES_NO_COLUMNS


def _encode_for_correlation(df: pd.DataFrame) -> pd.DataFrame:
    """Create a numeric-only frame with Yes/No columns mapped to 1/0."""
    encoded = pd.DataFrame(index=df.index)
    for col in ALL_NUMERIC_COLUMNS:
        if col in df.columns:
            encoded[col] = pd.to_numeric(df[col], errors="coerce")

    for col in BINARY_YES_NO_COLUMNS:
        if col in df.columns:
            encoded[col] = df[col].map({"Yes": 1, "No": 0})

    return encoded


def run_correlation_analysis(df: pd.DataFrame) -> dict[str, Any]:
    """Compute Pearson and Spearman correlation matrices and rank Attrition drivers."""
    encoded = _encode_for_correlation(df)
    if encoded.empty or "Attrition" not in encoded.columns:
        return {"error": "Insufficient numeric or target columns for correlation analysis."}

    pearson_df = encoded.corr(method="pearson").round(4)
    spearman_df = encoded.corr(method="spearman").round(4)

    target_drivers: list[dict[str, Any]] = []
    target_series = encoded["Attrition"]

    for col in encoded.columns:
        if col == "Attrition":
            continue
        valid = encoded[[col, "Attrition"]].dropna()
        if len(valid) < 3 or valid[col].nunique() < 2 or valid["Attrition"].nunique() < 2:
            continue

        pearson_r, pearson_p = stats.pearsonr(valid[col], valid["Attrition"])
        spearman_r, spearman_p = stats.spearmanr(valid[col], valid["Attrition"])
        target_drivers.append(
            {
                "feature": col,
                "pearson_r": safe_round(pearson_r, 4),
                "pearson_p_value": safe_round(pearson_p, 6),
                "spearman_rho": safe_round(spearman_r, 4),
                "spearman_p_value": safe_round(spearman_p, 6),
                "abs_pearson_r": safe_round(abs(pearson_r), 4),
                "direction": "Positive (Increases Attrition)" if pearson_r > 0 else "Negative (Reduces Attrition)",
            }
        )

    target_drivers.sort(key=lambda item: item["abs_pearson_r"] or 0.0, reverse=True)

    return {
        "columns": list(pearson_df.columns),
        "pearson_matrix": pearson_df.where(pd.notna(pearson_df), None).to_dict(orient="dict"),
        "spearman_matrix": spearman_df.where(pd.notna(spearman_df), None).to_dict(orient="dict"),
        "ranked_attrition_drivers": target_drivers,
    }
