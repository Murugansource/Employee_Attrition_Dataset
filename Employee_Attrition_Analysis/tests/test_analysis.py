"""Unit tests for EDA, statistical tests, correlation, and domain analysis modules."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.analysis import (
    run_attrition_analysis,
    run_bivariate_analysis,
    run_correlation_analysis,
    run_department_analysis,
    run_descriptive_analysis,
    run_multivariate_analysis,
    run_overtime_analysis,
    run_promotion_analysis,
    run_salary_analysis,
    run_satisfaction_analysis,
    run_univariate_analysis,
    run_workforce_analysis,
)
from backend.preprocessing.data_transformation import add_analytical_features


def make_analysis_dataframe() -> pd.DataFrame:
    """Create a 12-row dataset covering all 7 departments and attrition outcomes."""
    records = [
        ("EMP0000", 24, "Sales", 1, 1, 3200, 1, 1, "Yes", 32.0, "No", 3, 12, "Yes"),
        ("EMP0001", 26, "Sales", 1, 2, 3600, 2, 2, "Yes", 28.0, "No", 2, 18, "Yes"),
        ("EMP0002", 35, "Sales", 3, 7, 8500, 4, 3, "No", 8.0, "Yes", 4, 42, "No"),
        ("EMP0003", 29, "Engineering", 2, 3, 7200, 2, 2, "Yes", 22.0, "No", 4, 25, "Yes"),
        ("EMP0004", 42, "Engineering", 4, 11, 14800, 5, 4, "No", 5.0, "Yes", 4, 55, "No"),
        ("EMP0005", 38, "IT", 3, 6, 9800, 4, 3, "No", 10.0, "No", 3, 36, "No"),
        ("EMP0006", 27, "Operations", 1, 1, 3400, 1, 2, "Yes", 40.0, "No", 2, 10, "Yes"),
        ("EMP0007", 48, "Finance", 4, 15, 16200, 4, 4, "No", 7.0, "Yes", 3, 30, "No"),
        ("EMP0008", 33, "HR", 2, 5, 6100, 3, 3, "No", 12.0, "No", 3, 28, "No"),
        ("EMP0009", 31, "Marketing", 2, 4, 5800, 2, 2, "Yes", 26.0, "No", 3, 22, "Yes"),
        ("EMP0010", 52, "Operations", 5, 22, 19500, 5, 4, "No", 4.0, "Yes", 4, 48, "No"),
        ("EMP0011", 40, "IT", 3, 9, 10500, 3, 3, "No", 15.0, "No", 4, 32, "No"),
    ]
    columns = [
        "EmployeeID",
        "Age",
        "Department",
        "JobLevel",
        "YearsAtCompany",
        "MonthlyIncome",
        "JobSatisfaction",
        "WorkLifeBalance",
        "OverTime",
        "DistanceFromHome",
        "PromotionLast5Years",
        "PerformanceRating",
        "TrainingHoursLastYear",
        "Attrition",
    ]
    return add_analytical_features(pd.DataFrame(records, columns=columns))


class TestAnalysisModules(unittest.TestCase):
    """Verify all Milestone 2 EDA, statistical, and domain analysis modules."""

    def setUp(self) -> None:
        self.df = make_analysis_dataframe()

    def test_descriptive_and_univariate_analysis(self) -> None:
        desc = run_descriptive_analysis(self.df)
        self.assertEqual(desc["total_records"], 12)
        self.assertIn("MonthlyIncome", desc["numeric_summary"])
        self.assertIn("Department", desc["categorical_summary"])

        univ = run_univariate_analysis(self.df)
        self.assertIn("Age", univ["continuous"])
        self.assertIn("JobLevel", univ["ordinal"])
        self.assertIn("Attrition", univ["categorical"])

    def test_bivariate_multivariate_and_correlation(self) -> None:
        biv = run_bivariate_analysis(self.df)
        self.assertIn("OverTime", biv["categorical_and_cohort_vs_attrition"])
        self.assertIn("MonthlyIncome", biv["numeric_vs_attrition"])

        multi = run_multivariate_analysis(self.df)
        self.assertIn("overtime_by_work_life_balance", multi)
        self.assertIn("department_by_job_level", multi)

        corr = run_correlation_analysis(self.df)
        self.assertGreater(len(corr["ranked_attrition_drivers"]), 0)
        self.assertIn("pearson_matrix", corr)
        self.assertIn("spearman_matrix", corr)

    def test_domain_analysis_modules(self) -> None:
        attr = run_attrition_analysis(self.df)
        self.assertEqual(attr["overall"]["total_employees"], 12)
        self.assertEqual(attr["overall"]["attrition_count"], 5)

        dept = run_department_analysis(self.df)
        self.assertEqual(len(dept["department_summary"]), 7)

        salary = run_salary_analysis(self.df)
        self.assertIn("income_by_attrition", salary)

        sat = run_satisfaction_analysis(self.df)
        self.assertIn("by_job_satisfaction", sat)

        ot = run_overtime_analysis(self.df)
        self.assertIn("by_overtime", ot)

        promo = run_promotion_analysis(self.df)
        self.assertIn("tenured_high_performer_promotion_gaps", promo)

        wf = run_workforce_analysis(self.df)
        self.assertEqual(wf["total_headcount"], 12)

    def test_run_pipeline_end_to_end(self) -> None:
        from backend import main as pipeline_main

        raw_df = self.df[
            [
                "EmployeeID",
                "Age",
                "Department",
                "JobLevel",
                "YearsAtCompany",
                "MonthlyIncome",
                "JobSatisfaction",
                "WorkLifeBalance",
                "OverTime",
                "DistanceFromHome",
                "PromotionLast5Years",
                "PerformanceRating",
                "TrainingHoursLastYear",
                "Attrition",
            ]
        ]
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp = Path(tmp_dir)
            input_csv = tmp / "input.csv"
            cleaned_csv = tmp / "cleaned.csv"
            ready_csv = tmp / "ready.csv"
            quality_csv = tmp / "quality.csv"
            results_json = tmp / "results.json"
            reports_dir = tmp / "reports"
            raw_df.to_csv(input_csv, index=False)

            with (
                patch.object(pipeline_main, "CLEANED_DATA_FILE", cleaned_csv),
                patch.object(pipeline_main, "ANALYSIS_READY_FILE", ready_csv),
                patch.object(pipeline_main, "DATA_QUALITY_REPORT_FILE", quality_csv),
                patch.object(pipeline_main, "ANALYSIS_RESULTS_FILE", results_json),
                patch.object(pipeline_main, "REPORTS_DIR", reports_dir),
            ):
                results = pipeline_main.run_pipeline(input_path=input_csv)

            self.assertTrue(cleaned_csv.is_file())
            self.assertTrue(ready_csv.is_file())
            self.assertTrue(quality_csv.is_file())
            self.assertTrue(results_json.is_file())
            loaded_json = json.loads(results_json.read_text(encoding="utf-8"))
            self.assertEqual(
                loaded_json["domain_analyses"]["attrition"]["overall"]["total_employees"],
                12,
            )
            self.assertIn("correlation_analysis", results)
            self.assertEqual(len(list(reports_dir.glob("*.md"))), 10)


if __name__ == "__main__":
    unittest.main()
