"""Milestone 2 pipeline runner: preprocessing, data quality audit, EDA, and exports."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

# Ensure package imports work whether invoked via `python backend/main.py` or `python -m backend.main`.
_PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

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
from backend.config.settings import (
    ANALYSIS_READY_FILE,
    ANALYSIS_RESULTS_FILE,
    CLEANED_DATA_FILE,
    DATA_QUALITY_REPORT_FILE,
    ensure_directories,
    get_logger,
)
from backend.preprocessing import (
    build_analysis_ready_dataset,
    clean_dataset,
    get_dataset_overview,
    load_dataset,
)
from backend.config.settings import REPORTS_DIR
from backend.reporting import generate_reports

logger = get_logger(__name__)


def _json_default(obj: Any) -> Any:
    """Convert NumPy/Pandas scalars safely during JSON serialization."""
    if hasattr(obj, "item"):
        return obj.item()
    if isinstance(obj, Path):
        return str(obj)
    raise TypeError(f"Object of type {type(obj).__name__} is not JSON serializable")


def run_pipeline(input_path: str | Path | None = None) -> dict[str, Any]:
    """Execute end-to-end preprocessing, EDA, statistical analysis, and artifact export."""
    ensure_directories()

    raw_df = load_dataset(file_path=input_path)
    raw_overview = get_dataset_overview(raw_df)

    cleaned_df, quality_report_df, cleaning_audit = clean_dataset(
        raw_df,
        export_cleaned=True,
        cleaned_path=CLEANED_DATA_FILE,
        quality_report_path=DATA_QUALITY_REPORT_FILE,
    )
    analysis_df = build_analysis_ready_dataset(
        cleaned_df,
        export_csv=True,
        output_path=ANALYSIS_READY_FILE,
    )
    cleaned_overview = get_dataset_overview(analysis_df)

    results: dict[str, Any] = {
        "dataset_overview": {
            "raw": raw_overview,
            "cleaned_and_enriched": cleaned_overview,
        },
        "data_quality_audit": cleaning_audit,
        "data_quality_report_rows": quality_report_df.to_dict(orient="records"),
        "descriptive_statistics": run_descriptive_analysis(cleaned_df),
        "univariate_analysis": run_univariate_analysis(cleaned_df),
        "bivariate_analysis": run_bivariate_analysis(analysis_df),
        "multivariate_analysis": run_multivariate_analysis(analysis_df),
        "correlation_analysis": run_correlation_analysis(cleaned_df),
        "domain_analyses": {
            "attrition": run_attrition_analysis(analysis_df),
            "department": run_department_analysis(analysis_df),
            "salary": run_salary_analysis(analysis_df),
            "satisfaction": run_satisfaction_analysis(analysis_df),
            "overtime": run_overtime_analysis(analysis_df),
            "promotion": run_promotion_analysis(analysis_df),
            "workforce": run_workforce_analysis(analysis_df),
        },
    }

    ANALYSIS_RESULTS_FILE.parent.mkdir(parents=True, exist_ok=True)
    with ANALYSIS_RESULTS_FILE.open("w", encoding="utf-8") as handle:
        json.dump(results, handle, indent=2, default=_json_default)

    generated_reports = generate_reports(analysis_df, results, REPORTS_DIR)
    logger.info("Generated %s Markdown reports in: %s", len(generated_reports), REPORTS_DIR)

    logger.info("Saved full EDA and statistical results to: %s", ANALYSIS_RESULTS_FILE)
    return results


def _print_console_summary(results: dict[str, Any]) -> None:
    """Print concise pipeline highlights to stdout."""
    raw_shape = results["dataset_overview"]["raw"]["shape"]
    clean_shape = results["dataset_overview"]["cleaned_and_enriched"]["shape"]
    overall = results["domain_analyses"]["attrition"].get("overall", {})
    top_drivers = results["correlation_analysis"].get("ranked_attrition_drivers", [])[:5]

    print(f"Raw Shape: {raw_shape['rows']} rows x {raw_shape['columns']} cols")
    print(f"Analysis-Ready Shape: {clean_shape['rows']} rows x {clean_shape['columns']} cols")
    if overall:
        print(
            f"Overall Attrition: {overall['attrition_count']} / {overall['total_employees']} "
            f"({overall['attrition_rate_pct']}%)"
        )
    if top_drivers:
        print("Top Correlated Features with Attrition:")
        for driver in top_drivers:
            print(
                f"  - {driver['feature']}: Pearson r={driver['pearson_r']} "
                f"(p={driver['pearson_p_value']})"
            )


def main() -> None:
    """CLI entrypoint for running Milestone 2 data processing and EDA."""
    parser = argparse.ArgumentParser(
        description="Run employee attrition data preprocessing and exploratory data analysis."
    )
    parser.add_argument(
        "--input",
        type=str,
        default=None,
        help="Optional explicit path to Employee_Attrition_DataSet.csv",
    )
    args = parser.parse_args()

    try:
        results = run_pipeline(input_path=args.input)
        _print_console_summary(results)
    except FileNotFoundError as exc:
        logger.error("Pipeline halted: %s", exc)
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
