"""Bivariate statistical analysis comparing attributes against employee attrition."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from scipy import stats

from backend.analysis.descriptive_analysis import safe_round, summarize_attrition_by_group
from backend.config.settings import (
    ALL_NUMERIC_COLUMNS,
    CATEGORICAL_COLUMNS,
    ORDINAL_COLUMNS,
    TARGET_COLUMN,
)


def _cramers_v(chi2: float, n: int, r: int, c: int) -> float | None:
    """Compute Cramér's V effect size for a contingency table."""
    min_dim = min(r - 1, c - 1)
    if n == 0 or min_dim <= 0:
        return None
    return safe_round(np.sqrt(chi2 / (n * min_dim)), 4)


def test_categorical_vs_attrition(
    df: pd.DataFrame,
    feature_col: str,
    target_col: str = TARGET_COLUMN,
) -> dict[str, Any]:
    """Run Chi-square test of independence and attrition rate breakdown for a discrete feature."""
    breakdown = summarize_attrition_by_group(df, feature_col, target_col=target_col)
    ct = pd.crosstab(df[feature_col], df[target_col])

    chi2_val, p_val, dof = None, None, None
    cramers_v = None
    if ct.shape[0] >= 2 and ct.shape[1] >= 2:
        chi2_stat, p_value, degrees, _ = stats.chi2_contingency(ct)
        chi2_val = safe_round(chi2_stat, 4)
        p_val = safe_round(p_value, 6)
        dof = int(degrees)
        cramers_v = _cramers_v(float(chi2_stat), int(ct.values.sum()), ct.shape[0], ct.shape[1])

    return {
        "feature": feature_col,
        "breakdown": breakdown,
        "chi2_statistic": chi2_val,
        "p_value": p_val,
        "degrees_of_freedom": dof,
        "cramers_v": cramers_v,
        "statistically_significant_0_05": bool(p_val is not None and p_val < 0.05),
    }


def test_numeric_vs_attrition(
    df: pd.DataFrame,
    feature_col: str,
    target_col: str = TARGET_COLUMN,
) -> dict[str, Any]:
    """Compare numeric distributions between Attrition='Yes' and Attrition='No'."""
    yes_vals = pd.to_numeric(df.loc[df[target_col] == "Yes", feature_col], errors="coerce").dropna()
    no_vals = pd.to_numeric(df.loc[df[target_col] == "No", feature_col], errors="coerce").dropna()

    summary = {
        "attrition_yes_mean": safe_round(yes_vals.mean(), 2),
        "attrition_yes_median": safe_round(yes_vals.median(), 2),
        "attrition_yes_std": safe_round(yes_vals.std(ddof=1), 2),
        "attrition_no_mean": safe_round(no_vals.mean(), 2),
        "attrition_no_median": safe_round(no_vals.median(), 2),
        "attrition_no_std": safe_round(no_vals.std(ddof=1), 2),
    }
    if summary["attrition_yes_mean"] is not None and summary["attrition_no_mean"] is not None:
        summary["mean_difference_yes_minus_no"] = round(
            summary["attrition_yes_mean"] - summary["attrition_no_mean"], 2
        )
    else:
        summary["mean_difference_yes_minus_no"] = None

    t_stat, t_p = None, None
    u_stat, u_p = None, None
    if len(yes_vals) >= 2 and len(no_vals) >= 2:
        t_res = stats.ttest_ind(yes_vals, no_vals, equal_var=False)
        t_stat = safe_round(t_res.statistic, 4)
        t_p = safe_round(t_res.pvalue, 6)

        u_res = stats.mannwhitneyu(yes_vals, no_vals, alternative="two-sided")
        u_stat = safe_round(u_res.statistic, 2)
        u_p = safe_round(u_res.pvalue, 6)

    return {
        "feature": feature_col,
        "group_comparison": summary,
        "welch_t_statistic": t_stat,
        "welch_p_value": t_p,
        "mann_whitney_u": u_stat,
        "mann_whitney_p_value": u_p,
        "statistically_significant_0_05": bool(u_p is not None and u_p < 0.05),
    }


def run_bivariate_analysis(df: pd.DataFrame) -> dict[str, Any]:
    """Run bivariate analyses across all categorical, ordinal, and numeric features vs. Attrition."""
    if TARGET_COLUMN not in df.columns:
        return {"error": f"Target column '{TARGET_COLUMN}' not found."}

    discrete_features = [
        c for c in (CATEGORICAL_COLUMNS + ORDINAL_COLUMNS)
        if c != TARGET_COLUMN and c in df.columns
    ]
    cohort_features = [
        c for c in ("AgeGroup", "TenureGroup", "IncomeBand", "CommuteBand", "TrainingTier")
        if c in df.columns
    ]

    categorical_tests = {
        col: test_categorical_vs_attrition(df, col)
        for col in (discrete_features + cohort_features)
    }

    numeric_tests = {
        col: test_numeric_vs_attrition(df, col)
        for col in ALL_NUMERIC_COLUMNS
        if col in df.columns
    }

    ranked_categorical = sorted(
        [
            {
                "feature": col,
                "cramers_v": res["cramers_v"],
                "p_value": res["p_value"],
                "significant": res["statistically_significant_0_05"],
            }
            for col, res in categorical_tests.items()
            if res["cramers_v"] is not None
        ],
        key=lambda item: item["cramers_v"],
        reverse=True,
    )

    return {
        "categorical_and_cohort_vs_attrition": categorical_tests,
        "numeric_vs_attrition": numeric_tests,
        "ranked_categorical_associations": ranked_categorical,
    }
