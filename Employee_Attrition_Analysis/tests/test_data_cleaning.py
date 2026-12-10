"""Unit tests for data cleaning, missing values, duplicates, inconsistencies, and outliers."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.preprocessing.data_cleaning import clean_dataset
from backend.preprocessing.data_transformation import build_analysis_ready_dataset
from backend.preprocessing.outlier_detection import analyze_outliers, cap_outliers_iqr


def make_dirty_dataframe() -> pd.DataFrame:
    """Create a sample dataset containing duplicates, inconsistent text, nulls, and outliers."""
    rows = [
        {
            "EmployeeID": " emp0000 ",
            "Age": 28,
            "Department": " sales ",
            "JobLevel": 1,
            "YearsAtCompany": 2,
            "MonthlyIncome": 4200,
            "JobSatisfaction": 2,
            "WorkLifeBalance": 2,
            "OverTime": " yes ",
            "DistanceFromHome": 18.5,
            "PromotionLast5Years": "no",
            "PerformanceRating": 3,
            "TrainingHoursLastYear": 24,
            "Attrition": "YES",
        },
        {
            "EmployeeID": "EMP0000",  # duplicate ID after normalization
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
            "Age": None,
            "Department": "human resources",
            "JobLevel": 3,
            "YearsAtCompany": 8,
            "MonthlyIncome": 9000,
            "JobSatisfaction": 4,
            "WorkLifeBalance": 3,
            "OverTime": "No",
            "DistanceFromHome": 5.0,
            "PromotionLast5Years": "Yes",
            "PerformanceRating": 4,
            "TrainingHoursLastYear": 30,
            "Attrition": "No",
        },
        {
            "EmployeeID": "EMP0002",
            "Age": 35,
            "Department": "Engineering",
            "JobLevel": 2,
            "YearsAtCompany": 4,
            "MonthlyIncome": 500000,  # extreme outlier
            "JobSatisfaction": 3,
            "WorkLifeBalance": 3,
            "OverTime": "No",
            "DistanceFromHome": 12.0,
            "PromotionLast5Years": "No",
            "PerformanceRating": 3,
            "TrainingHoursLastYear": 20,
            "Attrition": "No",
        },
        {
            "EmployeeID": "EMP0003",
            "Age": 45,
            "Department": "IT",
            "JobLevel": 4,
            "YearsAtCompany": 12,
            "MonthlyIncome": 9500,
            "JobSatisfaction": 5,
            "WorkLifeBalance": 4,
            "OverTime": "No",
            "DistanceFromHome": 8.0,
            "PromotionLast5Years": "Yes",
            "PerformanceRating": 4,
            "TrainingHoursLastYear": 50,
            "Attrition": "No",
        },
        {
            "EmployeeID": "EMP0004",
            "Age": 31,
            "Department": "Finance",
            "JobLevel": 2,
            "YearsAtCompany": 3,
            "MonthlyIncome": 6500,
            "JobSatisfaction": 3,
            "WorkLifeBalance": 2,
            "OverTime": "Yes",
            "DistanceFromHome": 27.0,
            "PromotionLast5Years": "No",
            "PerformanceRating": 2,
            "TrainingHoursLastYear": 15,
            "Attrition": "Yes",
        },
    ]
    return pd.DataFrame(rows)


class TestDataCleaning(unittest.TestCase):
    """Tests for preprocessing cleaning and transformation pipeline."""

    def test_clean_dataset_exports_and_normalizes(self) -> None:
        raw_df = make_dirty_dataframe()
        with tempfile.TemporaryDirectory() as tmp_dir:
            cleaned_path = Path(tmp_dir) / "cleaned.csv"
            report_path = Path(tmp_dir) / "quality.csv"
            ready_path = Path(tmp_dir) / "ready.csv"

            cleaned_df, quality_df, audit = clean_dataset(
                raw_df,
                export_cleaned=True,
                cleaned_path=cleaned_path,
                quality_report_path=report_path,
            )

            self.assertTrue(cleaned_path.is_file())
            self.assertTrue(report_path.is_file())
            self.assertEqual(len(cleaned_df), 5)
            self.assertEqual(int(cleaned_df.isna().sum().sum()), 0)
            self.assertIn("HR", cleaned_df["Department"].tolist())
            self.assertEqual(cleaned_df.loc[0, "EmployeeID"], "EMP0000")
            self.assertEqual(audit["deduplication"]["exact_duplicates_removed"], 1)
            self.assertEqual(audit["deduplication"]["total_duplicates_removed"], 1)
            self.assertEqual(len(quality_df), 14)

            ready_df = build_analysis_ready_dataset(
                cleaned_df, export_csv=True, output_path=ready_path
            )
            self.assertTrue(ready_path.is_file())
            for derived_col in (
                "AttritionFlag",
                "OverTimeFlag",
                "PromotionFlag",
                "HighPerformerFlag",
                "AgeGroup",
                "TenureGroup",
                "IncomeBand",
                "CommuteBand",
                "TrainingTier",
            ):
                self.assertIn(derived_col, ready_df.columns)

    def test_outlier_detection_and_capping(self) -> None:
        raw_df = make_dirty_dataframe()
        cleaned_df, _, _ = clean_dataset(raw_df, export_cleaned=False)
        outliers = analyze_outliers(cleaned_df, columns=["MonthlyIncome"])
        self.assertGreaterEqual(outliers["MonthlyIncome"]["iqr"]["count"], 1)

        capped_df, capped_counts = cap_outliers_iqr(cleaned_df, columns=["MonthlyIncome"])
        self.assertGreaterEqual(capped_counts.get("MonthlyIncome", 0), 1)
        self.assertLess(capped_df["MonthlyIncome"].max(), 500000)


if __name__ == "__main__":
    unittest.main()
