/**
 * Generates concise dynamic executive insights from the currently filtered dashboard payload.
 */
window.DashboardInsights = (() => {
  function renderInsights(payload) {
    const el = document.getElementById("executiveInsightStrip");
    if (!el || !payload || !payload.dataset_loaded) return;

    const ov = payload.overview;
    const topDept = (payload.attrition.by_department || [])[0];
    const otYes = (payload.satisfaction.by_overtime || []).find((r) => r.OverTime === "Yes");
    const otNo = (payload.satisfaction.by_overtime || []).find((r) => r.OverTime === "No");

    const parts = [
      `<strong>Snapshot:</strong> ${ov.total_employees.toLocaleString()} employees analyzed — ` +
        `${ov.employees_left.toLocaleString()} left (${ov.overall_attrition_rate_pct}% attrition), ` +
        `${ov.employees_retained.toLocaleString()} retained.`,
    ];

    if (topDept) {
      parts.push(
        `<strong>Highest Attrition Dept:</strong> ${topDept.Department} (${topDept.attrition_rate_pct}%).`
      );
    }
    if (otYes && otNo) {
      parts.push(
        `<strong>Overtime Impact:</strong> OverTime=Yes attrition is ${otYes.attrition_rate_pct}% vs. ` +
          `${otNo.attrition_rate_pct}% for OverTime=No.`
      );
    }
    el.innerHTML = parts.join(" &nbsp;|&nbsp; ");
  }

  return { renderInsights };
})();
