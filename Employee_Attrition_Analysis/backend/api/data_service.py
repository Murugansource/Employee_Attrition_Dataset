"""Backend data service computing filtered KPIs and chart payloads for all 6 dashboards."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

from backend.analysis.descriptive_analysis import safe_round, summarize_attrition_by_group
from backend.config.settings import (
    ANALYSIS_READY_FILE,
    CLEANED_DATA_FILE,
    RAW_DATA_FILE,
    WORKSPACE_DATASET_DIR,
    get_logger,
)
from backend.preprocessing.data_cleaning import clean_dataset
from backend.preprocessing.data_loading import load_dataset
from backend.preprocessing.data_transformation import add_analytical_features, build_analysis_ready_dataset

logger = get_logger(__name__)


def load_active_dataset() -> tuple[pd.DataFrame | None, str | None]:
    """Load the best available dataset (analysis-ready -> cleaned -> raw)."""
    if ANALYSIS_READY_FILE.is_file():
        df = pd.read_csv(ANALYSIS_READY_FILE)
        return df, str(ANALYSIS_READY_FILE)

    if CLEANED_DATA_FILE.is_file():
        df = pd.read_csv(CLEANED_DATA_FILE)
        return add_analytical_features(df), str(CLEANED_DATA_FILE)

    for candidate in (RAW_DATA_FILE, WORKSPACE_DATASET_DIR / RAW_DATA_FILE.name):
        if candidate.is_file():
            raw_df = load_dataset(candidate)
            cleaned_df, _, _ = clean_dataset(raw_df, export_cleaned=True)
            ready_df = build_analysis_ready_dataset(cleaned_df, export_csv=True)
            return ready_df, str(candidate)

    return None, None


def filter_dataframe(
    df: pd.DataFrame,
    department: str | None = None,
    age_group: str | None = None,
    job_level: str | int | None = None,
    attrition: str | None = None,
) -> pd.DataFrame:
    """Apply interactive dashboard filters to the employee DataFrame."""
    filtered = df.copy()
    if "AgeGroup" not in filtered.columns or "TenureGroup" not in filtered.columns:
        filtered = add_analytical_features(filtered)

    if department and department.lower() != "all":
        filtered = filtered[filtered["Department"] == department]

    if age_group and age_group.lower() != "all":
        filtered = filtered[filtered["AgeGroup"] == age_group]

    if job_level is not None and str(job_level).lower() not in ("", "all"):
        try:
            level_int = int(job_level)
            filtered = filtered[filtered["JobLevel"] == level_int]
        except ValueError:
            pass

    if attrition and attrition.lower() != "all":
        filtered = filtered[filtered["Attrition"] == attrition]

    return filtered


def _histogram_series(series: pd.Series, bins: list[float], labels: list[str]) -> list[dict[str, Any]]:
    """Bucket a numeric series into labeled histogram bins preserving label order."""
    if series.empty:
        return [{"label": label, "count": 0} for label in labels]

    bucketed = pd.cut(pd.to_numeric(series, errors="coerce"), bins=bins, labels=labels, include_lowest=True)
    counts = bucketed.value_counts().reindex(labels, fill_value=0)
    return [{"label": str(label), "count": int(cnt)} for label, cnt in counts.items()]


def _tenure_attrition_series(df: pd.DataFrame) -> list[dict[str, Any]]:
    """Compute attrition count and rate across ordered tenure cohorts."""
    order = ["0-1 yrs", "2-5 yrs", "6-10 yrs", "11-20 yrs", "21+ yrs"]
    rows = summarize_attrition_by_group(df, "TenureGroup")
    lookup = {r["TenureGroup"]: r for r in rows}
    ordered = []
    for label in order:
        item = lookup.get(
            label,
            {
                "TenureGroup": label,
                "total_employees": 0,
                "attrition_count": 0,
                "retained_count": 0,
                "attrition_rate_pct": 0.0,
            },
        )
        ordered.append(item)
    return ordered


def _age_attrition_series(df: pd.DataFrame) -> list[dict[str, Any]]:
    """Compute attrition count and rate across ordered age brackets."""
    order = ["18-29", "30-39", "40-49", "50+"]
    rows = summarize_attrition_by_group(df, "AgeGroup")
    lookup = {r["AgeGroup"]: r for r in rows}
    return [
        lookup.get(
            label,
            {
                "AgeGroup": label,
                "total_employees": 0,
                "attrition_count": 0,
                "retained_count": 0,
                "attrition_rate_pct": 0.0,
            },
        )
        for label in order
    ]


def _ordered_group_attrition(df: pd.DataFrame, col: str, order: list[Any]) -> list[dict[str, Any]]:
    """Return attrition breakdown ordered by explicit category/numeric sequence."""
    rows = summarize_attrition_by_group(df, col)
    lookup = {r[col]: r for r in rows}
    return [
        lookup.get(
            key,
            {
                col: key,
                "total_employees": 0,
                "attrition_count": 0,
                "retained_count": 0,
                "attrition_rate_pct": 0.0,
            },
        )
        for key in order
    ]


def build_dashboard_payload(
    df: pd.DataFrame,
    filters: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Build complete KPI and chart payloads for Dashboards 1 through 6 + Department view."""
    if "AgeGroup" not in df.columns or "CommuteBand" not in df.columns:
        df = add_analytical_features(df)

    total = int(len(df))
    left_count = int((df["Attrition"] == "Yes").sum()) if total else 0
    retained_count = total - left_count
    attrition_rate = round((left_count / total) * 100, 2) if total else 0.0

    avg_income = safe_round(df["MonthlyIncome"].mean(), 2) if total else 0.0
    median_income = safe_round(df["MonthlyIncome"].median(), 2) if total else 0.0
    avg_satisfaction = safe_round(df["JobSatisfaction"].mean(), 2) if total else 0.0
    avg_wlb = safe_round(df["WorkLifeBalance"].mean(), 2) if total else 0.0
    overtime_rate = round(((df["OverTime"] == "Yes").mean() * 100), 2) if total else 0.0
    promotion_rate = round(((df["PromotionLast5Years"] == "Yes").mean() * 100), 2) if total else 0.0
    avg_training = safe_round(df["TrainingHoursLastYear"].mean(), 2) if total else 0.0
    avg_perf = safe_round(df["PerformanceRating"].mean(), 2) if total else 0.0
    avg_age = safe_round(df["Age"].mean(), 1) if total else 0.0
    avg_distance = safe_round(df["DistanceFromHome"].mean(), 1) if total else 0.0

    # Department-level metrics
    dept_rows = summarize_attrition_by_group(df, "Department")
    dept_salary = []
    if total:
        sal_grp = (
            df.groupby("Department", observed=False)["MonthlyIncome"]
            .agg(["mean", "median", "min", "max"])
            .reset_index()
        )
        for row in sal_grp.to_dict(orient="records"):
            dept_salary.append(
                {
                    "Department": row["Department"],
                    "avg_income": safe_round(row["mean"], 2),
                    "median_income": safe_round(row["median"], 2),
                    "min_income": safe_round(row["min"], 2),
                    "max_income": safe_round(row["max"], 2),
                }
            )
        dept_salary.sort(key=lambda r: r["avg_income"] or 0, reverse=True)

    # Job Level vs Monthly Income
    level_salary = []
    if total:
        lvl_grp = (
            df.groupby("JobLevel", observed=False)["MonthlyIncome"]
            .agg(["mean", "median", "count"])
            .reset_index()
            .sort_values("JobLevel")
        )
        for row in lvl_grp.to_dict(orient="records"):
            level_salary.append(
                {
                    "JobLevel": int(row["JobLevel"]),
                    "avg_income": safe_round(row["mean"], 2),
                    "median_income": safe_round(row["median"], 2),
                    "count": int(row["count"]),
                }
            )

    # Salary Distribution histogram
    salary_bins = [0, 4000, 7000, 10000, 14000, 18000, 1000000]
    salary_labels = ["<=4K", "4K-7K", "7K-10K", "10K-14K", "14K-18K", "18K+"]
    salary_dist = _histogram_series(df["MonthlyIncome"], salary_bins, salary_labels)

    # Training vs Performance
    training_vs_perf = []
    if total:
        tp_grp = (
            df.groupby("PerformanceRating", observed=False)
            .agg(
                count=("EmployeeID", "count"),
                avg_training_hours=("TrainingHoursLastYear", "mean"),
                attrition_rate_pct=("Attrition", lambda s: (s == "Yes").mean() * 100),
            )
            .reset_index()
            .sort_values("PerformanceRating")
        )
        for row in tp_grp.to_dict(orient="records"):
            training_vs_perf.append(
                {
                    "PerformanceRating": int(row["PerformanceRating"]),
                    "count": int(row["count"]),
                    "avg_training_hours": safe_round(row["avg_training_hours"], 2),
                    "attrition_rate_pct": safe_round(row["attrition_rate_pct"], 2),
                }
            )

    training_dist = _histogram_series(
        df["TrainingHoursLastYear"],
        [-1, 15, 30, 45, 60, 10000],
        ["0-15h", "16-30h", "31-45h", "46-60h", "60h+"],
    )

    age_dist = _histogram_series(
        df["Age"],
        [0, 25, 30, 35, 40, 45, 50, 55, 120],
        ["<=25", "26-30", "31-35", "36-40", "41-45", "46-50", "51-55", "56+"],
    )

    distance_dist = _histogram_series(
        df["DistanceFromHome"],
        [-1, 5, 10, 20, 30, 40, 1000],
        ["1-5", "6-10", "11-20", "21-30", "31-40", "41+"],
    )

    return {
        "dataset_loaded": True,
        "filters_applied": filters or {},
        "filter_options": {
            "departments": sorted(df["Department"].dropna().unique().tolist()) if total else [],
            "age_groups": ["18-29", "30-39", "40-49", "50+"],
            "job_levels": [1, 2, 3, 4, 5],
            "attrition": ["Yes", "No"],
        },
        "overview": {
            "total_employees": total,
            "employees_left": left_count,
            "employees_retained": retained_count,
            "overall_attrition_rate_pct": attrition_rate,
            "retention_rate_pct": round(100.0 - attrition_rate, 2) if total else 0.0,
            "department_distribution": dept_rows,
        },
        "attrition": {
            "overall": {
                "left": left_count,
                "retained": retained_count,
                "attrition_rate_pct": attrition_rate,
            },
            "by_department": dept_rows,
            "by_age_group": _age_attrition_series(df),
            "by_job_level": _ordered_group_attrition(df, "JobLevel", [1, 2, 3, 4, 5]),
            "by_tenure_group": _tenure_attrition_series(df),
        },
        "salary": {
            "kpis": {
                "avg_monthly_income": avg_income,
                "median_monthly_income": median_income,
                "avg_income_left": safe_round(
                    df.loc[df["Attrition"] == "Yes", "MonthlyIncome"].mean(), 2
                )
                if left_count
                else 0.0,
                "avg_income_retained": safe_round(
                    df.loc[df["Attrition"] == "No", "MonthlyIncome"].mean(), 2
                )
                if retained_count
                else 0.0,
            },
            "department_comparison": dept_salary,
            "job_level_vs_income": level_salary,
            "salary_distribution": salary_dist,
        },
        "satisfaction": {
            "kpis": {
                "avg_job_satisfaction": avg_satisfaction,
                "avg_work_life_balance": avg_wlb,
                "overtime_rate_pct": overtime_rate,
            },
            "by_job_satisfaction": _ordered_group_attrition(df, "JobSatisfaction", [1, 2, 3, 4, 5]),
            "by_work_life_balance": _ordered_group_attrition(df, "WorkLifeBalance", [1, 2, 3, 4]),
            "by_overtime": _ordered_group_attrition(df, "OverTime", ["Yes", "No"]),
        },
        "performance": {
            "kpis": {
                "promotion_rate_pct": promotion_rate,
                "avg_performance_rating": avg_perf,
                "avg_training_hours": avg_training,
            },
            "promotion_history": _ordered_group_attrition(df, "PromotionLast5Years", ["Yes", "No"]),
            "by_performance_rating": _ordered_group_attrition(df, "PerformanceRating", [1, 2, 3, 4]),
            "training_distribution": training_dist,
            "training_vs_performance": training_vs_perf,
        },
        "workforce": {
            "kpis": {
                "total_employees": total,
                "avg_age": avg_age,
                "avg_distance_from_home": avg_distance,
                "department_count": int(df["Department"].nunique()) if total else 0,
            },
            "age_distribution": age_dist,
            "department_distribution": dept_rows,
            "job_level_distribution": _ordered_group_attrition(df, "JobLevel", [1, 2, 3, 4, 5]),
            "distance_distribution": distance_dist,
            "by_commute_band": _ordered_group_attrition(
                df, "CommuteBand", ["Near (<=10)", "Moderate (11-25)", "Far (26+)"]
            ),
        },
        "department": {
            "attrition_by_department": dept_rows,
            "salary_by_department": dept_salary,
        },
    }
