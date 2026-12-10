"""Flask web server and REST API endpoints for the People Analytics dashboard."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

from flask import Flask, jsonify, request, send_from_directory
import pandas as pd

_PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

from backend.api.data_service import (
    build_dashboard_payload,
    filter_dataframe,
    load_active_dataset,
)
from backend.config.settings import BASE_DIR, RAW_DATA_FILE, get_logger
from backend.preprocessing.data_cleaning import clean_dataset
from backend.preprocessing.data_loading import load_dataset
from backend.preprocessing.data_transformation import build_analysis_ready_dataset

logger = get_logger(__name__)
FRONTEND_DIR: Path = BASE_DIR / "frontend"


def create_app(initial_df: pd.DataFrame | None = None) -> Flask:
    """Create and configure the Flask application serving APIs and frontend assets."""
    app = Flask(__name__, static_folder=None)
    app.config["ACTIVE_DF"] = initial_df
    app.config["DATA_SOURCE"] = "in_memory" if initial_df is not None else None

    if initial_df is None:
        loaded_df, source_path = load_active_dataset()
        app.config["ACTIVE_DF"] = loaded_df
        app.config["DATA_SOURCE"] = source_path

    def _get_filtered_df() -> tuple[pd.DataFrame | None, dict[str, str]]:
        df = app.config.get("ACTIVE_DF")
        filters = {
            "department": request.args.get("department", "All"),
            "age_group": request.args.get("age_group", "All"),
            "job_level": request.args.get("job_level", "All"),
            "attrition": request.args.get("attrition", "All"),
        }
        if df is None:
            return None, filters
        filtered = filter_dataframe(
            df,
            department=filters["department"],
            age_group=filters["age_group"],
            job_level=filters["job_level"],
            attrition=filters["attrition"],
        )
        return filtered, filters

    def _empty_response(filters: dict[str, str]) -> Any:
        return (
            jsonify(
                {
                    "dataset_loaded": False,
                    "message": (
                        "Dataset not loaded yet. Place Employee_Attrition_DataSet.csv in "
                        "backend/data/raw/ or upload it via the dashboard header."
                    ),
                    "filters_applied": filters,
                }
            ),
            200,
        )

    @app.get("/api/health")
    def health() -> Any:
        df = app.config.get("ACTIVE_DF")
        return jsonify(
            {
                "status": "ok",
                "dataset_loaded": df is not None,
                "row_count": int(len(df)) if df is not None else 0,
                "data_source": app.config.get("DATA_SOURCE"),
            }
        )

    @app.get("/api/dashboard")
    def get_dashboard() -> Any:
        filtered, filters = _get_filtered_df()
        if filtered is None:
            return _empty_response(filters)
        payload = build_dashboard_payload(filtered, filters=filters)
        full_df = app.config["ACTIVE_DF"]
        payload["filter_options"] = {
            "departments": sorted(full_df["Department"].dropna().unique().tolist()),
            "age_groups": ["18-29", "30-39", "40-49", "50+"],
            "job_levels": [1, 2, 3, 4, 5],
            "attrition": ["Yes", "No"],
        }
        return jsonify(payload)

    @app.get("/api/<section>")
    def get_section(section: str) -> Any:
        valid_sections = {
            "overview",
            "attrition",
            "salary",
            "satisfaction",
            "performance",
            "workforce",
            "department",
        }
        if section not in valid_sections:
            return jsonify({"error": f"Unknown dashboard section: {section}"}), 404

        filtered, filters = _get_filtered_df()
        if filtered is None:
            return _empty_response(filters)

        payload = build_dashboard_payload(filtered, filters=filters)
        return jsonify(
            {
                "dataset_loaded": True,
                "filters_applied": filters,
                "filter_options": payload["filter_options"],
                "data": payload[section],
            }
        )

    @app.post("/api/upload")
    def upload_csv() -> Any:
        if "file" not in request.files:
            return jsonify({"error": "No CSV file provided in 'file' field."}), 400
        uploaded = request.files["file"]
        if not uploaded.filename:
            return jsonify({"error": "Empty filename provided."}), 400

        RAW_DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
        uploaded.save(RAW_DATA_FILE)

        try:
            raw_df = load_dataset(RAW_DATA_FILE)
            cleaned_df, _, _ = clean_dataset(raw_df, export_cleaned=True)
            ready_df = build_analysis_ready_dataset(cleaned_df, export_csv=True)
        except Exception as exc:
            logger.exception("Failed to process uploaded CSV")
            return jsonify({"error": str(exc)}), 400

        app.config["ACTIVE_DF"] = ready_df
        app.config["DATA_SOURCE"] = str(RAW_DATA_FILE)
        return jsonify(
            {
                "status": "uploaded",
                "row_count": int(len(ready_df)),
                "message": "Dataset uploaded, cleaned, and loaded into dashboard.",
            }
        )

    @app.get("/")
    def serve_index() -> Any:
        return send_from_directory(FRONTEND_DIR, "index.html")

    @app.get("/<path:asset_path>")
    def serve_frontend_assets(asset_path: str) -> Any:
        target = FRONTEND_DIR / asset_path
        if target.is_file():
            return send_from_directory(FRONTEND_DIR, asset_path)
        return jsonify({"error": "Resource not found"}), 404

    return app


if __name__ == "__main__":
    flask_app = create_app()
    flask_app.run(host="127.0.0.1", port=5000, debug=False)
