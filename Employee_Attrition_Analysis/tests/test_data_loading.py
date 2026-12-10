"""Unit tests for CSV dataset discovery, loading, schema validation, and overview."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.config.settings import EXPECTED_COLUMNS
from backend.preprocessing.data_loading import load_dataset, validate_columns
from backend.preprocessing.data_overview import get_dataset_overview


def make_sample_dataframe() -> pd.DataFrame:
    """Construct a minimal valid DataFrame matching the 14-column HR schema."""
    return pd.DataFrame(
        [
            {
                "EmployeeID": "EMP0000",
                "Age": 28,
                "Department": "Sales",
                "JobLevel": 1,
                "YearsAtCompany": 2,
                "MonthlyIncome": 4200,
                "JobSatisfaction": 2,
                "WorkLifeBalance": 2,
                "OverTime": "Yes",
                "DistanceFromHome": 18.5,
                "PromotionLast5Years": "No",
                "PerformanceRating": 3,
                "TrainingHoursLastYear": 24,
                "Attrition": "Yes",
            },
            {
                "EmployeeID": "EMP0001",
                "Age": 41,
                "Department": "Engineering",
                "JobLevel": 3,
                "YearsAtCompany": 9,
                "MonthlyIncome": 11500,
                "JobSatisfaction": 4,
                "WorkLifeBalance": 3,
                "OverTime": "No",
                "DistanceFromHome": 6.0,
                "PromotionLast5Years": "Yes",
                "PerformanceRating": 4,
                "TrainingHoursLastYear": 45,
                "Attrition": "No",
            },
        ]
    )


class TestDataLoading(unittest.TestCase):
    """Tests for data_loading and data_overview modules."""

    def test_validate_columns_detects_missing_and_extra(self) -> None:
        df = make_sample_dataframe().drop(columns=["OverTime"])
        df["ExtraCol"] = 1
        result = validate_columns(df, EXPECTED_COLUMNS)
        self.assertEqual(result["missing_columns"], ["OverTime"])
        self.assertEqual(result["extra_columns"], ["ExtraCol"])

    def test_load_dataset_from_explicit_csv(self) -> None:
        df = make_sample_dataframe()
        with tempfile.TemporaryDirectory() as tmp_dir:
            csv_path = Path(tmp_dir) / "sample.csv"
            df.to_csv(csv_path, index=False)

            loaded = load_dataset(csv_path)
            self.assertEqual(loaded.shape, (2, 14))
            self.assertEqual(list(loaded.columns), EXPECTED_COLUMNS)

    def test_load_dataset_missing_required_column_raises(self) -> None:
        df = make_sample_dataframe().drop(columns=["Attrition"])
        with tempfile.TemporaryDirectory() as tmp_dir:
            csv_path = Path(tmp_dir) / "bad_schema.csv"
            df.to_csv(csv_path, index=False)

            with self.assertRaises(ValueError):
                load_dataset(csv_path, strict_schema=True)

    def test_get_dataset_overview_structure(self) -> None:
        df = make_sample_dataframe()
        overview = get_dataset_overview(df, sample_rows=1)
        self.assertEqual(overview["shape"], {"rows": 2, "columns": 14})
        self.assertEqual(len(overview["first_records"]), 1)
        self.assertEqual(len(overview["last_records"]), 1)
        self.assertEqual(overview["first_records"][0]["EmployeeID"], "EMP0000")
        self.assertEqual(overview["last_records"][0]["EmployeeID"], "EMP0001")


if __name__ == "__main__":
    unittest.main()
