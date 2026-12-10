"""Dataset structural inspection: head/tail records, shape, dtypes, and memory usage."""

from __future__ import annotations

from typing import Any

import pandas as pd

from backend.config.settings import ALL_NUMERIC_COLUMNS, CATEGORICAL_COLUMNS


def get_dataset_overview(df: pd.DataFrame, sample_rows: int = 5) -> dict[str, Any]:
    """Inspect dataset dimensions, head/tail rows, column names, and data types."""
    rows, cols = df.shape
    column_info: list[dict[str, Any]] = []

    for col in df.columns:
        series = df[col]
        column_info.append(
            {
                "column": col,
                "dtype": str(series.dtype),
                "non_null_count": int(series.notna().sum()),
                "null_count": int(series.isna().sum()),
                "unique_count": int(series.nunique(dropna=True)),
                "sample_values": [
                    val.item() if hasattr(val, "item") else val
                    for val in series.dropna().head(3).tolist()
                ],
            }
        )

    numeric_cols = [c for c in ALL_NUMERIC_COLUMNS if c in df.columns]
    categorical_cols = [c for c in CATEGORICAL_COLUMNS if c in df.columns]

    return {
        "shape": {"rows": int(rows), "columns": int(cols)},
        "column_names": list(df.columns),
        "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
        "numeric_columns": numeric_cols,
        "categorical_columns": categorical_cols,
        "memory_usage_bytes": int(df.memory_usage(deep=True).sum()),
        "first_records": df.head(sample_rows).to_dict(orient="records"),
        "last_records": df.tail(sample_rows).to_dict(orient="records"),
        "column_details": column_info,
    }
