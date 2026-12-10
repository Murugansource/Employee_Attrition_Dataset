"""Missing value detection and imputation utilities."""

from __future__ import annotations

from typing import Any

import pandas as pd

from backend.config.settings import ALL_NUMERIC_COLUMNS, CATEGORICAL_COLUMNS, ID_COLUMN, TARGET_COLUMN


def detect_missing_values(df: pd.DataFrame) -> dict[str, Any]:
    """Summarize missing value counts and percentages across all columns."""
    total_rows = len(df)
    per_column: dict[str, dict[str, float | int]] = {}

    for col in df.columns:
        null_count = int(df[col].isna().sum())
        pct = round((null_count / total_rows) * 100, 4) if total_rows > 0 else 0.0
        per_column[col] = {
            "missing_count": null_count,
            "missing_pct": pct,
        }

    total_missing = int(df.isna().sum().sum())
    rows_with_missing = int(df.isna().any(axis=1).sum())
    return {
        "total_missing_cells": total_missing,
        "rows_with_missing": rows_with_missing,
        "columns_with_missing": [c for c, info in per_column.items() if info["missing_count"] > 0],
        "per_column": per_column,
    }


def handle_missing_values(df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Impute or drop missing values using domain-appropriate rules."""
    cleaned = df.copy()
    actions: list[dict[str, Any]] = []

    critical_cols = [c for c in (ID_COLUMN, TARGET_COLUMN) if c in cleaned.columns]
    if critical_cols:
        before_rows = len(cleaned)
        cleaned = cleaned.dropna(subset=critical_cols)
        dropped = before_rows - len(cleaned)
        if dropped > 0:
            actions.append(
                {
                    "column": ",".join(critical_cols),
                    "action": "drop_rows",
                    "count": int(dropped),
                    "strategy": "Drop records missing primary identifier or Attrition target",
                }
            )

    for col in cleaned.columns:
        missing_count = int(cleaned[col].isna().sum())
        if missing_count == 0:
            continue

        if col in ALL_NUMERIC_COLUMNS or pd.api.types.is_numeric_dtype(cleaned[col]):
            median_val = cleaned[col].median()
            fill_value = 0 if pd.isna(median_val) else median_val
            cleaned[col] = cleaned[col].fillna(fill_value)
            strategy = f"median ({fill_value})"
        elif col in CATEGORICAL_COLUMNS or pd.api.types.is_object_dtype(cleaned[col]) or isinstance(cleaned[col].dtype, pd.CategoricalDtype):
            mode_series = cleaned[col].mode(dropna=True)
            fill_value = mode_series.iloc[0] if not mode_series.empty else "Unknown"
            cleaned[col] = cleaned[col].fillna(fill_value)
            strategy = f"mode ({fill_value})"
        else:
            continue

        actions.append(
            {
                "column": col,
                "action": "impute",
                "count": missing_count,
                "strategy": strategy,
            }
        )

    return cleaned, {
        "actions": actions,
        "remaining_missing_cells": int(cleaned.isna().sum().sum()),
    }
