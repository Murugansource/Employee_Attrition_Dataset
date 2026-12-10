"""Duplicate row and EmployeeID uniqueness checks."""

from __future__ import annotations

from typing import Any

import pandas as pd

from backend.config.settings import ID_COLUMN


def check_duplicates(df: pd.DataFrame, id_column: str = ID_COLUMN) -> dict[str, Any]:
    """Identify exact duplicate rows and duplicate primary identifiers."""
    exact_mask = df.duplicated(keep="first")
    exact_count = int(exact_mask.sum())

    id_dup_count = 0
    duplicate_ids: list[Any] = []
    if id_column in df.columns:
        id_mask = df.duplicated(subset=[id_column], keep="first")
        id_dup_count = int(id_mask.sum())
        if id_dup_count > 0:
            duplicate_ids = df.loc[id_mask, id_column].dropna().unique().tolist()[:25]

    return {
        "exact_duplicate_rows": exact_count,
        "duplicate_id_rows": id_dup_count,
        "sample_duplicate_ids": duplicate_ids,
    }


def remove_duplicates(df: pd.DataFrame, id_column: str = ID_COLUMN) -> tuple[pd.DataFrame, dict[str, int]]:
    """Remove exact duplicate rows and duplicate EmployeeID records, keeping first."""
    before_rows = len(df)
    deduped = df.drop_duplicates(keep="first")
    exact_removed = before_rows - len(deduped)

    id_removed = 0
    if id_column in deduped.columns:
        after_exact = len(deduped)
        deduped = deduped.drop_duplicates(subset=[id_column], keep="first")
        id_removed = after_exact - len(deduped)

    return deduped.reset_index(drop=True), {
        "exact_duplicates_removed": int(exact_removed),
        "id_duplicates_removed": int(id_removed),
        "total_duplicates_removed": int(exact_removed + id_removed),
    }
