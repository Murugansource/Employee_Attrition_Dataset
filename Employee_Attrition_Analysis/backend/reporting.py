"""Generate Markdown executive and domain reports from processed employee data."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd


def _pct(numerator: int, denominator: int) -> float:
    return round((numerator / denominator) * 100, 2) if denominator else 0.0


def _department_table(df: pd.DataFrame) -> str:
    rows = (
        df.groupby("Department")
        .agg(
            Employees=("EmployeeID", "count"),
            Attrition=("Attrition", lambda values: int((values == "Yes").sum())),
            AvgIncome=("MonthlyIncome", "mean"),
        )
        .reset_index()
    )
    rows["AttritionRate"] = rows.apply(
        lambda row: _pct(int(row["Attrition"]), int(row["Employees"])), axis=1
    )
    rows = rows.sort_values("AttritionRate", ascending=False)

    lines = [
        "| Department | Employees | Attrition | Attrition Rate | Average Monthly Income |",
        "|---|---:|---:|---:|---:|",
    ]
    for row in rows.itertuples(index=False):
        lines.append(
            f"| {row.Department} | {int(row.Employees)} | {int(row.Attrition)} "
            f"| {row.AttritionRate:.2f}% | ${row.AvgIncome:,.2f} |"
        )
    return "\n".join(lines)


def generate_reports(df: pd.DataFrame, results: dict[str, Any], output_dir: str | Path) -> list[Path]:
    """Write one executive summary and nine domain/business reports."""
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)

    total = len(df)
    left = int((df["Attrition"] == "Yes").sum())
    retained = total - left
    attrition_rate = _pct(left, total)
    top_drivers = results.get("correlation_analysis", {}).get("ranked_attrition_drivers", [])[:5]
    department_table = _department_table(df)

    executive = f"""# Executive Summary

## Workforce Snapshot

- Total employees analyzed: **{total:,}**
- Employees who left: **{left:,}**
- Retained employees: **{retained:,}**
- Overall attrition rate: **{attrition_rate:.2f}%**

## Department Attrition

{department_table}

## Strongest Recorded Associations with Attrition

| Feature | Pearson r | Interpretation |
|---|---:|---|
"""
    for driver in top_drivers:
        executive += (
            f"| {driver['feature']} | {driver['pearson_r']} "
            f"| {driver['direction']} |\n"
        )
    executive += "\nAssociations do not prove causation.\n"

    attrition = f"""# Employee Attrition Report

- Attrition rate: **{attrition_rate:.2f}%**
- Employees left: **{left:,}**
- Retained employees: **{retained:,}**

## Department Summary

{department_table}

## Main Recorded Drivers

"""
    for driver in top_drivers:
        attrition += f"- **{driver['feature']}**: Pearson r = {driver['pearson_r']}\n"

    department = f"""# Department Report

{department_table}

Department figures are based on the cleaned and analysis-ready dataset.
"""

    salary = df.groupby("Department")["MonthlyIncome"].mean().sort_values(ascending=False)
    salary_lines = ["# Salary Report", "", "| Department | Average Monthly Income |", "|---|---:|"]
    for department_name, income in salary.items():
        salary_lines.append(f"| {department_name} | ${income:,.2f} |")
    salary_lines.extend(
        [
            "",
            f"- Overall average monthly income: **${df['MonthlyIncome'].mean():,.2f}**",
            f"- Average income for employees who left: **${df.loc[df['Attrition'] == 'Yes', 'MonthlyIncome'].mean():,.2f}**",
            f"- Average income for retained employees: **${df.loc[df['Attrition'] == 'No', 'MonthlyIncome'].mean():,.2f}**",
        ]
    )

    satisfaction = f"""# Satisfaction Report

- Average job satisfaction: **{df['JobSatisfaction'].mean():.2f} / 5**
- Average work-life balance: **{df['WorkLifeBalance'].mean():.2f} / 4**
- Overtime rate: **{_pct(int((df['OverTime'] == 'Yes').sum()), total):.2f}%**

## Attrition by Job Satisfaction

"""
    for score in sorted(df["JobSatisfaction"].unique()):
        subset = df[df["JobSatisfaction"] == score]
        left_count = int((subset["Attrition"] == "Yes").sum())
        satisfaction += (
            f"- Score {score}: {left_count} left out of {len(subset)} "
            f"({_pct(left_count, len(subset)):.2f}% attrition)\n"
        )

    overtime = f"""# Overtime Report

"""
    for status in ("Yes", "No"):
        subset = df[df["OverTime"] == status]
        left_count = int((subset["Attrition"] == "Yes").sum())
        overtime += (
            f"- OverTime={status}: {left_count} left out of {len(subset)} "
            f"({_pct(left_count, len(subset)):.2f}% attrition)\n"
        )

    promotion = f"""# Promotion Report

"""
    for status in ("Yes", "No"):
        subset = df[df["PromotionLast5Years"] == status]
        left_count = int((subset["Attrition"] == "Yes").sum())
        promotion += (
            f"- PromotionLast5Years={status}: {left_count} left out of {len(subset)} "
            f"({_pct(left_count, len(subset)):.2f}% attrition)\n"
        )

    performance = f"""# Performance Report

- Average performance rating: **{df['PerformanceRating'].mean():.2f} / 4**
- Average training hours: **{df['TrainingHoursLastYear'].mean():.2f}**

## Attrition by Performance Rating

"""
    for rating in sorted(df["PerformanceRating"].unique()):
        subset = df[df["PerformanceRating"] == rating]
        left_count = int((subset["Attrition"] == "Yes").sum())
        performance += (
            f"- Rating {rating}: {left_count} left out of {len(subset)} "
            f"({_pct(left_count, len(subset)):.2f}% attrition)\n"
        )

    workforce = f"""# Workforce Report

- Average age: **{df['Age'].mean():.2f} years**
- Average company tenure: **{df['YearsAtCompany'].mean():.2f} years**
- Average distance from home: **{df['DistanceFromHome'].mean():.2f}**
- Departments represented: **{df['Department'].nunique()}**

## Department Headcount

{department_table}
"""

    insights = executive.replace(
        "# Executive Summary",
        "# Business Insights",
        1,
    ) + "\n## Recommended Review Areas\n\n"
    insights += "- Review overtime workload and work-life balance outcomes.\n"
    insights += "- Compare compensation and promotion patterns across departments.\n"
    insights += "- Investigate high-risk age, tenure, and job-level groups.\n"
    insights += "- Use these associations for investigation, not as causal claims.\n"

    reports = {
        "executive_summary.md": executive,
        "attrition_report.md": attrition,
        "department_report.md": department,
        "salary_report.md": "\n".join(salary_lines),
        "satisfaction_report.md": satisfaction,
        "overtime_report.md": overtime,
        "promotion_report.md": promotion,
        "performance_report.md": performance,
        "workforce_report.md": workforce,
        "business_insights.md": insights,
    }

    generated: list[Path] = []
    for filename, content in reports.items():
        path = output / filename
        path.write_text(content, encoding="utf-8")
        generated.append(path)
    return generated
