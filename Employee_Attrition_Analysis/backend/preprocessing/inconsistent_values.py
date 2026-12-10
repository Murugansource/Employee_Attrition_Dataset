"""Detection and standardization of inconsistent categorical and numeric values."""

from __future__ import annotations

from typing import Any

import pandas as pd

from backend.config.settings import (
    ALL_NUMERIC_COLUMNS,
    BINARY_YES_NO_COLUMNS,
    ID_COLUMN,
    NUMERIC_BOUNDS,
    VALID_CATEGORIES,
)

_DEPARTMENT_CANONICAL: dict[str, str] = {
    "sales": "Sales",
    "finance": "Finance",
    "hr": "HR",
    "human resources": "HR",
    "it": "IT",
    "information technology": "IT",
    "engineering": "Engineering",
    "eng": "Engineering",
    "operations": "Operations",
    "ops": "Operations",
    "marketing": "Marketing",
    "mkt": "Marketing",
}

_YES_NO_CANONICAL: dict[str, str] = {
    "yes": "Yes",
    "y": "Yes",
    "true": "Yes",
    "1": "Yes",
    "no": "No",
    "n": "No",
    "false": "No",
    "0": "No",
}


def detect_inconsistent_values(df: pd.DataFrame) -> dict[str, Any]:
    """Audit categorical casing/whitespace issues, unexpected categories, and out-of-bounds numerics."""
    categorical_issues: dict[str, dict[str, Any]] = {}
    numeric_range_issues: dict[str, dict[str, Any]] = {}
    whitespace_or_case_issues = 0

    for col, allowed in VALID_CATEGORIES.items():
        if col not in df.columns:
            continue
        series = df[col].dropna().astype(str)
        stripped = series.str.strip()
        ws_diffs = int((series != stripped).sum())
        whitespace_or_case_issues += ws_diffs

        unexpected = sorted(set(stripped.unique()) - set(allowed))
        if ws_diffs > 0 or unexpected:
            categorical_issues[col] = {
                "whitespace_issues": ws_diffs,
                "unexpected_values": unexpected,
                "unexpected_count": int(stripped.isin(unexpected).sum()),
            }

    for col, (low, high) in NUMERIC_BOUNDS.items():
        if col not in df.columns:
            continue
        numeric_series = pd.to_numeric(df[col], errors="coerce")
        non_numeric = int(numeric_series.isna().sum() - df[col].isna().sum())
        out_of_bounds = int(((numeric_series < low) | (numeric_series > high)).sum())
        if non_numeric > 0 or out_of_bounds > 0:
            numeric_range_issues[col] = {
                "non_numeric_values": non_numeric,
                "out_of_bounds_count": out_of_bounds,
                "valid_min": low,
                "valid_max": high,
            }

    id_issues = 0
    if ID_COLUMN in df.columns:
        id_series = df[ID_COLUMN].dropna().astype(str)
        id_issues = int((id_series != id_series.str.strip().str.upper()).sum())

    return {
        "categorical_issues": categorical_issues,
        "numeric_range_issues": numeric_range_issues,
        "id_format_issues": id_issues,
        "total_issue_columns": len(categorical_issues) + len(numeric_range_issues),
    }


def standardize_values(df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Normalize string formatting, canonical categories, and numeric types."""
    cleaned = df.copy()
    standardized_counts: dict[str, int] = {}

    if ID_COLUMN in cleaned.columns:
        mask = cleaned[ID_COLUMN].notna()
        before = cleaned.loc[mask, ID_COLUMN].astype(str)
        after = before.str.strip().str.upper()
        changed = int((before != after).sum())
        cleaned.loc[mask, ID_COLUMN] = after
        if changed:
            standardized_counts[ID_COLUMN] = changed

    if "Department" in cleaned.columns:
        mask = cleaned["Department"].notna()
        before = cleaned.loc[mask, "Department"].astype(str)
        mapped = before.str.strip().str.lower().map(lambda val: _DEPARTMENT_CANONICAL.get(val, val.title()))
        changed = int((before != mapped).sum())
        cleaned.loc[mask, "Department"] = mapped
        if changed:
            standardized_counts["Department"] = changed

    for col in BINARY_YES_NO_COLUMNS:
        if col not in cleaned.columns:
            continue
        mask = cleaned[col].notna()
        before = cleaned.loc[mask, col].astype(str)
        mapped = before.str.strip().str.lower().map(lambda val: _YES_NO_CANONICAL.get(val, val.strip().title()))
        changed = int((before != mapped).sum())
        cleaned.loc[mask, col] = mapped
        if changed:
            standardized_counts[col] = changed

    coerced_to_na: dict[str, int] = {}
    for col in ALL_NUMERIC_COLUMNS:
        if col not in cleaned.columns:
            continue
        before_na = int(cleaned[col].isna().sum())
        cleaned[col] = pd.to_numeric(cleaned[col], errors="coerce")
        after_na = int(cleaned[col].isna().sum())
        if after_na > before_na:
            coerced_to_na[col] = after_na - before_na

        if col in NUMERIC_BOUNDS:
            low, high = NUMERIC_BOUNDS[col]
            invalid_mask = (cleaned[col] < low) | (cleaned[col] > high)
            if invalid_mask.any():
                cleaned.loc[invalid_mask, col] = pd.NA
                coerced_to_na[col] = coerced_to_na.get(col, 0) + int(invalid_mask.sum())

    return cleaned, {
        "standardized_columns": standardized_counts,
        "invalid_numerics_set_to_na": coerced_to_na,
    }
