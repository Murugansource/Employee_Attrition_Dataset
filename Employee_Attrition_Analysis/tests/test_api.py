"""Unit and integration tests for backend REST API routes and dashboard filtering."""

from __future__ import annotations

import io
import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.api.routes import create_app
from tests.test_analysis import make_analysis_dataframe


class TestDashboardAPI(unittest.TestCase):
    """Verify Flask API endpoints, filtering, and section payloads."""

    def setUp(self) -> None:
        self.df = make_analysis_dataframe()
        self.app = create_app(initial_df=self.df)
        self.client = self.app.test_client()

    def test_health_and_dashboard_payload(self) -> None:
        health_resp = self.client.get("/api/health")
        self.assertEqual(health_resp.status_code, 200)
        health_data = health_resp.get_json()
        self.assertTrue(health_data["dataset_loaded"])
        self.assertEqual(health_data["row_count"], 12)

        dash_resp = self.client.get("/api/dashboard")
        self.assertEqual(dash_resp.status_code, 200)
        payload = dash_resp.get_json()
        self.assertEqual(payload["overview"]["total_employees"], 12)
        self.assertEqual(payload["overview"]["employees_left"], 5)
        self.assertEqual(payload["overview"]["employees_retained"], 7)
        for key in ("overview", "attrition", "salary", "satisfaction", "performance", "workforce"):
            self.assertIn(key, payload)

    def test_dashboard_filters(self) -> None:
        resp = self.client.get("/api/dashboard?department=Sales&attrition=Yes")
        self.assertEqual(resp.status_code, 200)
        payload = resp.get_json()
        self.assertEqual(payload["overview"]["total_employees"], 2)
        self.assertEqual(payload["overview"]["employees_left"], 2)
        self.assertEqual(payload["overview"]["overall_attrition_rate_pct"], 100.0)

        lvl_resp = self.client.get("/api/dashboard?job_level=1")
        self.assertEqual(lvl_resp.status_code, 200)
        self.assertEqual(lvl_resp.get_json()["overview"]["total_employees"], 3)

    def test_section_endpoints_and_static_index(self) -> None:
        for section in (
            "overview",
            "attrition",
            "salary",
            "satisfaction",
            "performance",
            "workforce",
            "department",
        ):
            resp = self.client.get(f"/api/{section}")
            self.assertEqual(resp.status_code, 200)
            self.assertTrue(resp.get_json()["dataset_loaded"])

        bad_resp = self.client.get("/api/nonexistent")
        self.assertEqual(bad_resp.status_code, 404)

        with self.client.get("/") as index_resp:
            self.assertEqual(index_resp.status_code, 200)
            self.assertIn(b"Dashboard 1: Executive Overview", index_resp.data)

        for asset in (
            "/css/style.css",
            "/js/dashboard.js",
            "/pages/overview.html",
            "/pages/attrition.html",
            "/pages/salary.html",
            "/pages/satisfaction.html",
            "/pages/performance.html",
            "/pages/workforce.html",
            "/pages/department.html",
        ):
            with self.client.get(asset) as asset_resp:
                self.assertEqual(asset_resp.status_code, 200, msg=f"Failed to serve {asset}")

    def test_empty_app_reports_dataset_not_loaded(self) -> None:
        empty_app = create_app(initial_df=None)
        empty_app.config["ACTIVE_DF"] = None
        client = empty_app.test_client()
        resp = client.get("/api/dashboard")
        self.assertEqual(resp.status_code, 200)
        self.assertFalse(resp.get_json()["dataset_loaded"])

    def test_department_section_payload(self) -> None:
        resp = self.client.get("/api/department")
        self.assertEqual(resp.status_code, 200)
        payload = resp.get_json()
        self.assertTrue(payload["dataset_loaded"])
        department_data = payload["data"]
        self.assertIn("attrition_by_department", department_data)
        self.assertIn("salary_by_department", department_data)
        self.assertEqual(len(department_data["attrition_by_department"]), 7)

    def test_upload_endpoint_validation(self) -> None:
        resp = self.client.post("/api/upload", data={"file": (io.BytesIO(b""), "")})
        self.assertEqual(resp.status_code, 400)


if __name__ == "__main__":
    unittest.main()
