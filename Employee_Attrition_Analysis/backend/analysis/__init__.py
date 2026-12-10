"""Analysis package exports."""

from backend.analysis.attrition_analysis import run_attrition_analysis
from backend.analysis.bivariate_analysis import run_bivariate_analysis
from backend.analysis.correlation_analysis import run_correlation_analysis
from backend.analysis.department_analysis import run_department_analysis
from backend.analysis.descriptive_analysis import run_descriptive_analysis, summarize_attrition_by_group
from backend.analysis.multivariate_analysis import run_multivariate_analysis
from backend.analysis.overtime_analysis import run_overtime_analysis
from backend.analysis.promotion_analysis import run_promotion_analysis
from backend.analysis.salary_analysis import run_salary_analysis
from backend.analysis.satisfaction_analysis import run_satisfaction_analysis
from backend.analysis.univariate_analysis import run_univariate_analysis
from backend.analysis.workforce_analysis import run_workforce_analysis

__all__ = [
    "run_attrition_analysis",
    "run_bivariate_analysis",
    "run_correlation_analysis",
    "run_department_analysis",
    "run_descriptive_analysis",
    "run_multivariate_analysis",
    "run_overtime_analysis",
    "run_promotion_analysis",
    "run_salary_analysis",
    "run_satisfaction_analysis",
    "run_univariate_analysis",
    "run_workforce_analysis",
    "summarize_attrition_by_group",
]
