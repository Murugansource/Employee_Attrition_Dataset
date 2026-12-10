"""Dataset discovery, CSV loading via Pandas, and schema validation."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

import pandas as pd

from backend.config.settings import (
    DATASET_FILENAME,
    EXPECTED_COLUMNS,
    RAW_DATA_DIR,
    RAW_DATA_FILE,
    WORKSPACE_DATASET_DIR,
    get_logger,
)

logger = get_logger(__name__)


def resolve_dataset_path(file_path: str | Path | None = None) -> Path:
    """Locate the raw CSV dataset across standard project and workspace locations."""
    if file_path is not None:
        candidate = Path(file_path)
        if candidate.is_file():
            return candidate
        raise FileNotFoundError(f"Dataset file not found at specified path: {candidate}")

    candidates: list[Path] = [
        RAW_DATA_FILE,
        WORKSPACE_DATASET_DIR / DATASET_FILENAME,
    ]
    for directory in (RAW_DATA_DIR, WORKSPACE_DATASET_DIR):
        if directory.is_dir():
            csv_files = sorted(directory.glob("*.csv"))
            candidates.extend(csv_files)

    for candidate in candidates:
        if candidate.is_file():
            return candidate

    raise FileNotFoundError(
        "No raw CSV dataset found. Expected 'Employee_Attrition_DataSet.csv' in "
        f"'{RAW_DATA_DIR}' or '{WORKSPACE_DATASET_DIR}'."
    )


def validate_columns(
    df: pd.DataFrame,
    expected_columns: Iterable[str] = EXPECTED_COLUMNS,
) -> dict[str, list[str]]:
    """Compare loaded DataFrame columns against the expected schema."""
    expected = list(expected_columns)
    actual = list(df.columns)
    missing = [col for col in expected if col not in actual]
    extra = [col for col in actual if col not in expected]
    return {
        "expected_columns": expected,
        "actual_columns": actual,
        "missing_columns": missing,
        "extra_columns": extra,
    }


def load_dataset(
    file_path: str | Path | None = None,
    strict_schema: bool = True,
) -> pd.DataFrame:
    """Load the employee attrition CSV dataset into a Pandas DataFrame."""
    resolved_path = resolve_dataset_path(file_path)
    logger.info("Loading dataset from: %s", resolved_path)

    df = pd.read_csv(resolved_path)
    df.columns = [str(col).strip() for col in df.columns]

    schema_check = validate_columns(df)
    if strict_schema and schema_check["missing_columns"]:
        raise ValueError(
            f"Dataset is missing required columns: {schema_check['missing_columns']}"
        )

    logger.info(
        "Loaded dataset successfully: %d rows, %d columns.",
        df.shape[0],
        df.shape[1],
    )
    return df


def save_dataset(df: pd.DataFrame, output_path: str | Path) -> Path:
    """Persist a DataFrame to CSV, creating parent directories automatically."""
    target = Path(output_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(target, index=False)
    logger.info("Exported dataset (%d rows, %d cols) to: %s", len(df), df.shape[1], target)
    return target
