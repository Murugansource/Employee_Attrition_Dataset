/**
 * Main dashboard controller: coordinates section navigation, filter updates, KPIs, and all 6 dashboards.
 */
document.addEventListener("DOMContentLoaded", () => {
  const pageMode = document.body.dataset.page || "all";
  let activeSection = pageMode === "all" ? "overview" : pageMode;
  let lastPayload = null;

  const SECTION_META = {
    overview: {
      title: "Dashboard 1: Executive Overview",
      subtitle: "Enterprise headcount, retention balance, and department-wise workforce footprint",
    },
    attrition: {
      title: "Dashboard 2: Employee Attrition Analysis",
      subtitle: "Turnover patterns across department, age group, job level, and company tenure",
    },
    salary: {
      title: "Dashboard 3: Salary and Compensation Analysis",
      subtitle: "Monthly income benchmarks, department pay gaps, job-level progression, and distribution",
    },
    satisfaction: {
      title: "Dashboard 4: Employee Satisfaction Analysis",
      subtitle: "Job satisfaction, work-life balance, and overtime burnout impact on attrition",
    },
    performance: {
      title: "Dashboard 5: Promotion and Performance Analysis",
      subtitle: "Promotion history, performance ratings, and training hours vs. performance",
    },
    workforce: {
      title: "Dashboard 6: Workforce Analysis",
      subtitle: "Age structure, departmental mix, career-level pyramid, and commute distance distribution",
    },
    department: {
      title: "Department Deep-Dive",
      subtitle: "Cross-departmental attrition rates and compensation benchmarks",
    },
  };

  function setText(id, value) {
    const el = document.getElementById(id);
    if (el) el.textContent = value;
  }

  function formatNumber(val) {
    return Number(val || 0).toLocaleString();
  }

  function formatCurrency(val) {
    return `$${Number(val || 0).toLocaleString(undefined, { maximumFractionDigits: 0 })}`;
  }

  function switchSection(sectionName) {
    activeSection = sectionName;
    const meta = SECTION_META[sectionName] || SECTION_META.overview;
    setText("pageTitle", meta.title);
    setText("pageSubtitle", meta.subtitle);

    document.querySelectorAll("[data-section-panel]").forEach((panel) => {
      panel.classList.toggle("hidden", panel.dataset.sectionPanel !== sectionName);
    });

    document.querySelectorAll("[data-nav-target]").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.navTarget === sectionName);
    });

    const sidebar = document.getElementById("sidebarNav");
    if (sidebar) sidebar.classList.remove("open");

    if (lastPayload && lastPayload.dataset_loaded) {
      renderActiveSection(lastPayload);
    }
  }

  function renderOverview(payload) {
    const ov = payload.overview;
    setText("kpiTotalEmployees", formatNumber(ov.total_employees));
    setText("kpiEmployeesLeft", formatNumber(ov.employees_left));
    setText("kpiEmployeesRetained", formatNumber(ov.employees_retained));
    setText("kpiAttritionRate", `${ov.overall_attrition_rate_pct}%`);
    setText("kpiRetentionShare", `${ov.retention_rate_pct}% workforce retained`);

    const depts = ov.department_distribution || [];
    const { PALETTE, DEPT_COLORS, barChart, doughnutChart } = window.DashboardCharts;

    barChart(
      "chartOverviewDeptHeadcount",
      depts.map((d) => d.Department),
      [
        {
          label: "Retained",
          data: depts.map((d) => d.retained_count),
          backgroundColor: PALETTE.emeraldSoft,
          borderRadius: 6,
        },
        {
          label: "Left (Attrition)",
          data: depts.map((d) => d.attrition_count),
          backgroundColor: PALETTE.roseSoft,
          borderRadius: 6,
        },
      ],
      { xTitle: "Department", yTitle: "Employee Count", stacked: true }
    );

    doughnutChart(
      "chartOverviewDeptShare",
      depts.map((d) => d.Department),
      depts.map((d) => d.total_employees),
      DEPT_COLORS
    );
  }

  function renderAttrition(payload) {
    const attr = payload.attrition;
    const { PALETTE, barChart, doughnutChart, mixedBarLineChart } = window.DashboardCharts;

    doughnutChart(
      "chartAttritionOverall",
      ["Retained (No)", "Left (Yes)"],
      [attr.overall.retained, attr.overall.left],
      [PALETTE.emerald, PALETTE.rose]
    );

    const byDept = attr.by_department || [];
    mixedBarLineChart(
      "chartAttritionByDept",
      byDept.map((d) => d.Department),
      {
        label: "Employees Left",
        data: byDept.map((d) => d.attrition_count),
        backgroundColor: PALETTE.indigoSoft,
        borderRadius: 6,
      },
      {
        label: "Attrition Rate (%)",
        data: byDept.map((d) => d.attrition_rate_pct),
        borderColor: PALETTE.rose,
        backgroundColor: PALETTE.rose,
        tension: 0.3,
      },
      "Department",
      "Attrition Count",
      "Attrition Rate (%)"
    );

    const byAge = attr.by_age_group || [];
    mixedBarLineChart(
      "chartAttritionByAge",
      byAge.map((d) => d.AgeGroup),
      {
        label: "Employees Left",
        data: byAge.map((d) => d.attrition_count),
        backgroundColor: PALETTE.skySoft,
        borderRadius: 6,
      },
      {
        label: "Attrition Rate (%)",
        data: byAge.map((d) => d.attrition_rate_pct),
        borderColor: PALETTE.amber,
        backgroundColor: PALETTE.amber,
        tension: 0.3,
      },
      "Age Group",
      "Attrition Count",
      "Attrition Rate (%)"
    );

    const byLevel = attr.by_job_level || [];
    barChart(
      "chartAttritionByLevel",
      byLevel.map((d) => `Level ${d.JobLevel}`),
      [
        {
          label: "Attrition Rate (%)",
          data: byLevel.map((d) => d.attrition_rate_pct),
          backgroundColor: PALETTE.roseSoft,
          borderRadius: 6,
        },
      ],
      { xTitle: "Job Level", yTitle: "Attrition Rate (%)" }
    );

    const byTenure = attr.by_tenure_group || [];
    mixedBarLineChart(
      "chartAttritionByTenure",
      byTenure.map((d) => d.TenureGroup),
      {
        label: "Total Employees",
        data: byTenure.map((d) => d.total_employees),
        backgroundColor: PALETTE.tealSoft,
        borderRadius: 6,
      },
      {
        label: "Attrition Rate (%)",
        data: byTenure.map((d) => d.attrition_rate_pct),
        borderColor: PALETTE.rose,
        backgroundColor: PALETTE.rose,
        tension: 0.35,
      },
      "Years at Company",
      "Headcount",
      "Attrition Rate (%)"
    );
  }

  function renderSalary(payload) {
    const sal = payload.salary;
    const { PALETTE, barChart, lineChart } = window.DashboardCharts;

    setText("kpiAvgIncome", formatCurrency(sal.kpis.avg_monthly_income));
    setText("kpiMedianIncome", formatCurrency(sal.kpis.median_monthly_income));
    setText("kpiIncomeRetained", formatCurrency(sal.kpis.avg_income_retained));
    setText("kpiIncomeLeft", formatCurrency(sal.kpis.avg_income_left));

    const deptSal = sal.department_comparison || [];
    barChart(
      "chartSalaryByDept",
      deptSal.map((d) => d.Department),
      [
        {
          label: "Avg Monthly Income ($)",
          data: deptSal.map((d) => d.avg_income),
          backgroundColor: PALETTE.indigoSoft,
          borderRadius: 6,
        },
        {
          label: "Median Monthly Income ($)",
          data: deptSal.map((d) => d.median_income),
          backgroundColor: PALETTE.tealSoft,
          borderRadius: 6,
        },
      ],
      { xTitle: "Department", yTitle: "Monthly Income ($)" }
    );

    const lvlSal = sal.job_level_vs_income || [];
    lineChart(
      "chartSalaryByLevel",
      lvlSal.map((d) => `Level ${d.JobLevel}`),
      [
        {
          label: "Average Income ($)",
          data: lvlSal.map((d) => d.avg_income),
          borderColor: PALETTE.indigo,
          backgroundColor: "rgba(79, 70, 229, 0.14)",
          fill: true,
          tension: 0.3,
        },
        {
          label: "Median Income ($)",
          data: lvlSal.map((d) => d.median_income),
          borderColor: PALETTE.teal,
          backgroundColor: PALETTE.teal,
          tension: 0.3,
        },
      ],
      { xTitle: "Job Level", yTitle: "Monthly Income ($)" }
    );

    const dist = sal.salary_distribution || [];
    barChart(
      "chartSalaryDistribution",
      dist.map((d) => d.label),
      [
        {
          label: "Employee Count",
          data: dist.map((d) => d.count),
          backgroundColor: PALETTE.skySoft,
          borderRadius: 6,
        },
      ],
      { xTitle: "Monthly Income Bracket", yTitle: "Employees" }
    );
  }

  function renderSatisfaction(payload) {
    const sat = payload.satisfaction;
    const { PALETTE, barChart, mixedBarLineChart } = window.DashboardCharts;

    setText("kpiAvgSatisfaction", `${sat.kpis.avg_job_satisfaction} / 5`);
    setText("kpiAvgWLB", `${sat.kpis.avg_work_life_balance} / 4`);
    setText("kpiOvertimeRate", `${sat.kpis.overtime_rate_pct}%`);

    const bySat = sat.by_job_satisfaction || [];
    barChart(
      "chartJobSatisfactionDist",
      bySat.map((d) => `Score ${d.JobSatisfaction}`),
      [
        {
          label: "Retained",
          data: bySat.map((d) => d.retained_count),
          backgroundColor: PALETTE.emeraldSoft,
          borderRadius: 6,
        },
        {
          label: "Left",
          data: bySat.map((d) => d.attrition_count),
          backgroundColor: PALETTE.roseSoft,
          borderRadius: 6,
        },
      ],
      { xTitle: "Job Satisfaction Score (1–5)", yTitle: "Employees", stacked: true }
    );

    const byWlb = sat.by_work_life_balance || [];
    mixedBarLineChart(
      "chartWorkLifeBalance",
      byWlb.map((d) => `Rating ${d.WorkLifeBalance}`),
      {
        label: "Headcount",
        data: byWlb.map((d) => d.total_employees),
        backgroundColor: PALETTE.tealSoft,
        borderRadius: 6,
      },
      {
        label: "Attrition Rate (%)",
        data: byWlb.map((d) => d.attrition_rate_pct),
        borderColor: PALETTE.rose,
        backgroundColor: PALETTE.rose,
        tension: 0.3,
      },
      "Work-Life Balance (1–4)",
      "Employees",
      "Attrition Rate (%)"
    );

    const byOt = sat.by_overtime || [];
    mixedBarLineChart(
      "chartOvertimeVsAttrition",
      byOt.map((d) => `OverTime: ${d.OverTime}`),
      {
        label: "Employees Left",
        data: byOt.map((d) => d.attrition_count),
        backgroundColor: PALETTE.amberSoft,
        borderRadius: 6,
      },
      {
        label: "Attrition Rate (%)",
        data: byOt.map((d) => d.attrition_rate_pct),
        borderColor: PALETTE.rose,
        backgroundColor: PALETTE.rose,
        tension: 0.2,
      },
      "OverTime Status",
      "Attrition Count",
      "Attrition Rate (%)"
    );

    barChart(
      "chartSatisfactionVsAttrition",
      bySat.map((d) => `Satisfaction ${d.JobSatisfaction}`),
      [
        {
          label: "Attrition Rate (%)",
          data: bySat.map((d) => d.attrition_rate_pct),
          backgroundColor: PALETTE.roseSoft,
          borderRadius: 6,
        },
      ],
      { xTitle: "Job Satisfaction Level", yTitle: "Attrition Rate (%)" }
    );
  }

  function renderPerformance(payload) {
    const perf = payload.performance;
    const { PALETTE, barChart, mixedBarLineChart } = window.DashboardCharts;

    setText("kpiPromotionRate", `${perf.kpis.promotion_rate_pct}%`);
    setText("kpiAvgPerformance", `${perf.kpis.avg_performance_rating} / 4`);
    setText("kpiAvgTraining", `${perf.kpis.avg_training_hours} hrs`);

    const promo = perf.promotion_history || [];
    mixedBarLineChart(
      "chartPromotionHistory",
      promo.map((d) => `Promoted: ${d.PromotionLast5Years}`),
      {
        label: "Total Employees",
        data: promo.map((d) => d.total_employees),
        backgroundColor: PALETTE.indigoSoft,
        borderRadius: 6,
      },
      {
        label: "Attrition Rate (%)",
        data: promo.map((d) => d.attrition_rate_pct),
        borderColor: PALETTE.rose,
        backgroundColor: PALETTE.rose,
        tension: 0.25,
      },
      "Promotion in Last 5 Years",
      "Employees",
      "Attrition Rate (%)"
    );

    const ratings = perf.by_performance_rating || [];
    mixedBarLineChart(
      "chartPerformanceRating",
      ratings.map((d) => `Rating ${d.PerformanceRating}`),
      {
        label: "Total Employees",
        data: ratings.map((d) => d.total_employees),
        backgroundColor: PALETTE.tealSoft,
        borderRadius: 6,
      },
      {
        label: "Attrition Rate (%)",
        data: ratings.map((d) => d.attrition_rate_pct),
        borderColor: PALETTE.amber,
        backgroundColor: PALETTE.amber,
        tension: 0.3,
      },
      "Performance Rating (1–4)",
      "Employees",
      "Attrition Rate (%)"
    );

    const trainDist = perf.training_distribution || [];
    barChart(
      "chartTrainingHours",
      trainDist.map((d) => d.label),
      [
        {
          label: "Employees",
          data: trainDist.map((d) => d.count),
          backgroundColor: PALETTE.skySoft,
          borderRadius: 6,
        },
      ],
      { xTitle: "Annual Training Hours", yTitle: "Employee Count" }
    );

    const tvp = perf.training_vs_performance || [];
    mixedBarLineChart(
      "chartTrainingVsPerformance",
      tvp.map((d) => `Rating ${d.PerformanceRating}`),
      {
        label: "Avg Training Hours",
        data: tvp.map((d) => d.avg_training_hours),
        backgroundColor: PALETTE.indigoSoft,
        borderRadius: 6,
      },
      {
        label: "Attrition Rate (%)",
        data: tvp.map((d) => d.attrition_rate_pct),
        borderColor: PALETTE.rose,
        backgroundColor: PALETTE.rose,
        tension: 0.3,
      },
      "Performance Rating",
      "Avg Training Hours",
      "Attrition Rate (%)"
    );
  }

  function renderWorkforce(payload) {
    const wf = payload.workforce;
    const { PALETTE, DEPT_COLORS, barChart, doughnutChart } = window.DashboardCharts;

    setText("kpiWorkforceHeadcount", formatNumber(wf.kpis.total_employees));
    setText("kpiWorkforceAvgAge", `${wf.kpis.avg_age} yrs`);
    setText("kpiWorkforceAvgDist", `${wf.kpis.avg_distance_from_home} units`);
    setText("kpiWorkforceDepts", formatNumber(wf.kpis.department_count));

    const ageDist = wf.age_distribution || [];
    barChart(
      "chartWorkforceAge",
      ageDist.map((d) => d.label),
      [
        {
          label: "Employees",
          data: ageDist.map((d) => d.count),
          backgroundColor: PALETTE.indigoSoft,
          borderRadius: 6,
        },
      ],
      { xTitle: "Age Bracket", yTitle: "Employee Count" }
    );

    const depts = wf.department_distribution || [];
    doughnutChart(
      "chartWorkforceDept",
      depts.map((d) => d.Department),
      depts.map((d) => d.total_employees),
      DEPT_COLORS
    );

    const levels = wf.job_level_distribution || [];
    barChart(
      "chartWorkforceJobLevel",
      levels.map((d) => `Level ${d.JobLevel}`),
      [
        {
          label: "Employees",
          data: levels.map((d) => d.total_employees),
          backgroundColor: PALETTE.tealSoft,
          borderRadius: 6,
        },
      ],
      { xTitle: "Job Level (1–5)", yTitle: "Employee Count" }
    );

    const dist = wf.distance_distribution || [];
    barChart(
      "chartWorkforceDistance",
      dist.map((d) => d.label),
      [
        {
          label: "Employees",
          data: dist.map((d) => d.count),
          backgroundColor: PALETTE.amberSoft,
          borderRadius: 6,
        },
      ],
      { xTitle: "Distance From Home", yTitle: "Employee Count" }
    );
  }

  function renderDepartmentDeepDive(payload) {
    const depts = payload.attrition.by_department || [];
    const sal = payload.salary.department_comparison || [];
    const { PALETTE, barChart, mixedBarLineChart } = window.DashboardCharts;

    mixedBarLineChart(
      "chartDeptDeepAttrition",
      depts.map((d) => d.Department),
      {
        label: "Headcount",
        data: depts.map((d) => d.total_employees),
        backgroundColor: PALETTE.indigoSoft,
        borderRadius: 6,
      },
      {
        label: "Attrition Rate (%)",
        data: depts.map((d) => d.attrition_rate_pct),
        borderColor: PALETTE.rose,
        backgroundColor: PALETTE.rose,
        tension: 0.3,
      },
      "Department",
      "Headcount",
      "Attrition Rate (%)"
    );

    barChart(
      "chartDeptDeepSalary",
      sal.map((d) => d.Department),
      [
        {
          label: "Average Monthly Income ($)",
          data: sal.map((d) => d.avg_income),
          backgroundColor: PALETTE.tealSoft,
          borderRadius: 6,
        },
      ],
      { xTitle: "Department", yTitle: "Average Monthly Income ($)" }
    );
  }

  function renderActiveSection(payload) {
    if (activeSection === "overview") renderOverview(payload);
    else if (activeSection === "attrition") renderAttrition(payload);
    else if (activeSection === "salary") renderSalary(payload);
    else if (activeSection === "satisfaction") renderSatisfaction(payload);
    else if (activeSection === "performance") renderPerformance(payload);
    else if (activeSection === "workforce") renderWorkforce(payload);
    else if (activeSection === "department") renderDepartmentDeepDive(payload);
    window.DashboardInsights.renderInsights(payload);
  }

  async function refreshDashboard(filters) {
    try {
      const payload = await window.PeopleAnalyticsAPI.fetchDashboard(filters);
      lastPayload = payload;

      const banner = document.getElementById("datasetNoticeBanner");
      const statusDot = document.getElementById("datasetStatusDot");
      const statusText = document.getElementById("datasetStatusText");

      if (!payload.dataset_loaded) {
        if (banner) banner.classList.remove("hidden");
        if (statusDot) statusDot.classList.remove("online");
        if (statusText) statusText.textContent = "No dataset loaded";
        return;
      }

      if (banner) banner.classList.add("hidden");
      if (statusDot) statusDot.classList.add("online");
      if (statusText) {
        statusText.textContent = `Active: ${payload.overview.total_employees.toLocaleString()} records`;
      }

      if (payload.filter_options && payload.filter_options.departments) {
        window.DashboardFilters.populateDepartments(payload.filter_options.departments);
      }

      renderActiveSection(payload);
    } catch (err) {
      console.error("Failed to load dashboard data:", err);
    }
  }

  // Sidebar navigation bindings
  document.querySelectorAll("[data-nav-target]").forEach((btn) => {
    btn.addEventListener("click", (event) => {
      if (pageMode === "all") {
        event.preventDefault();
        switchSection(btn.dataset.navTarget);
      }
    });
  });

  // Mobile sidebar drawer
  const mobileBtn = document.getElementById("mobileMenuBtn");
  const sidebar = document.getElementById("sidebarNav");
  if (mobileBtn && sidebar) {
    mobileBtn.addEventListener("click", () => sidebar.classList.toggle("open"));
  }

  // CSV Upload handler
  const uploadInput = document.getElementById("csvUploadInput");
  if (uploadInput) {
    uploadInput.addEventListener("change", async (e) => {
      const file = e.target.files && e.target.files[0];
      if (!file) return;
      try {
        await window.PeopleAnalyticsAPI.uploadCsvFile(file);
        await refreshDashboard(window.DashboardFilters.getState());
      } catch (err) {
        alert(`Failed to load CSV: ${err.message}`);
      }
    });
  }

  window.DashboardFilters.bindEvents((filters) => refreshDashboard(filters));
  switchSection(activeSection);
  refreshDashboard(window.DashboardFilters.getState());
});
