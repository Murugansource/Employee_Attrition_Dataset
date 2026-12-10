"""Central configuration, schema definitions, paths, and logging setup."""

from __future__ import annotations

import logging
from pathlib import Path

BASE_DIR: Path = Path(__file__).resolve().parents[2]
WORKSPACE_DATASET_DIR: Path = BASE_DIR.parent / "dataset"

DATA_DIR: Path = BASE_DIR / "backend" / "data"
RAW_DATA_DIR: Path = DATA_DIR / "raw"
PROCESSED_DATA_DIR: Path = DATA_DIR / "processed"
OUTPUT_DATA_DIR: Path = DATA_DIR / "output"
LOGS_DIR: Path = BASE_DIR / "logs"
REPORTS_DIR: Path = BASE_DIR / "reports"

DATASET_FILENAME: str = "Employee_Attrition_DataSet.csv"
RAW_DATA_FILE: Path = RAW_DATA_DIR / DATASET_FILENAME
CLEANED_DATA_FILE: Path = PROCESSED_DATA_DIR / "cleaned_employee_data.csv"
ANALYSIS_READY_FILE: Path = PROCESSED_DATA_DIR / "analysis_ready_employee_data.csv"
DATA_QUALITY_REPORT_FILE: Path = OUTPUT_DATA_DIR / "data_quality_report.csv"
ANALYSIS_RESULTS_FILE: Path = OUTPUT_DATA_DIR / "analysis_results.json"
LOG_FILE: Path = LOGS_DIR / "project.log"

ID_COLUMN: str = "EmployeeID"
TARGET_COLUMN: str = "Attrition"

EXPECTED_COLUMNS: list[str] = [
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

CONTINUOUS_NUMERIC_COLUMNS: list[str] = [
    "Age",
    "YearsAtCompany",
    "MonthlyIncome",
    "DistanceFromHome",
    "TrainingHoursLastYear",
]

ORDINAL_COLUMNS: list[str] = [
    "JobLevel",
    "JobSatisfaction",
    "WorkLifeBalance",
    "PerformanceRating",
]

ALL_NUMERIC_COLUMNS: list[str] = CONTINUOUS_NUMERIC_COLUMNS + ORDINAL_COLUMNS

CATEGORICAL_COLUMNS: list[str] = [
    "Department",
    "OverTime",
    "PromotionLast5Years",
    "Attrition",
]

BINARY_YES_NO_COLUMNS: list[str] = [
    "OverTime",
    "PromotionLast5Years",
    "Attrition",
]

VALID_CATEGORIES: dict[str, list[str]] = {
    "Department": [
        "Sales",
        "Finance",
        "HR",
        "IT",
        "Engineering",
        "Operations",
        "Marketing",
    ],
    "OverTime": ["Yes", "No"],
    "PromotionLast5Years": ["Yes", "No"],
    "Attrition": ["Yes", "No"],
}

NUMERIC_BOUNDS: dict[str, tuple[float, float]] = {
    "Age": (18, 70),
    "JobLevel": (1, 5),
    "YearsAtCompany": (0, 50),
    "MonthlyIncome": (1, 1_000_000),
    "JobSatisfaction": (1, 5),
    "WorkLifeBalance": (1, 4),
    "DistanceFromHome": (0.0, 500.0),
    "PerformanceRating": (1, 4),
    "TrainingHoursLastYear": (0, 2_000),
}

INTEGER_COLUMNS: list[str] = [
    "Age",
    "JobLevel",
    "YearsAtCompany",
    "MonthlyIncome",
    "JobSatisfaction",
    "WorkLifeBalance",
    "PerformanceRating",
    "TrainingHoursLastYear",
]


def ensure_directories() -> None:
    """Create required data and log directories if they do not exist."""
    for directory in (RAW_DATA_DIR, PROCESSED_DATA_DIR, OUTPUT_DATA_DIR, LOGS_DIR):
        directory.mkdir(parents=True, exist_ok=True)


def get_logger(name: str = "workforce_retention") -> logging.Logger:
    """Return a configured logger writing to console and logs/project.log."""
    ensure_directories()
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)
    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)
    logger.addHandler(stream_handler)

    return logger
