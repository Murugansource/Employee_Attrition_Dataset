/**
 * Dynamic API client with local CSV fallback when opened directly from disk.
 */
window.PeopleAnalyticsAPI = (() => {
  let localRows = null;

  function parseCsvText(csvText) {
    const lines = csvText.trim().split(/\r?\n/);
    if (lines.length < 2) return [];
    const headers = lines[0].split(",").map((h) => h.trim().replace(/^"|"$/g, ""));
    const records = [];

    for (let i = 1; i < lines.length; i += 1) {
      const line = lines[i].trim();
      if (!line) continue;
      const values = line.split(",").map((v) => v.trim().replace(/^"|"$/g, ""));
      const row = {};
      headers.forEach((header, idx) => {
        row[header] = values[idx] !== undefined ? values[idx] : "";
      });
      row.Age = Number(row.Age);
      row.JobLevel = Number(row.JobLevel);
      row.YearsAtCompany = Number(row.YearsAtCompany);
      row.MonthlyIncome = Number(row.MonthlyIncome);
      row.JobSatisfaction = Number(row.JobSatisfaction);
      row.WorkLifeBalance = Number(row.WorkLifeBalance);
      row.DistanceFromHome = Number(row.DistanceFromHome);
      row.PerformanceRating = Number(row.PerformanceRating);
      row.TrainingHoursLastYear = Number(row.TrainingHoursLastYear);
      row.AgeGroup =
        row.Age <= 29 ? "18-29" : row.Age <= 39 ? "30-39" : row.Age <= 49 ? "40-49" : "50+";
      row.TenureGroup =
        row.YearsAtCompany <= 1
          ? "0-1 yrs"
          : row.YearsAtCompany <= 5
            ? "2-5 yrs"
            : row.YearsAtCompany <= 10
              ? "6-10 yrs"
              : row.YearsAtCompany <= 20
                ? "11-20 yrs"
                : "21+ yrs";
      row.CommuteBand =
        row.DistanceFromHome <= 10
          ? "Near (<=10)"
          : row.DistanceFromHome <= 25
            ? "Moderate (11-25)"
            : "Far (26+)";
      records.push(row);
    }
    return records;
  }

  function groupAttrition(rows, key, orderedKeys = null) {
    const map = new Map();
    rows.forEach((r) => {
      const val = r[key];
      if (!map.has(val)) {
        map.set(val, { [key]: val, total_employees: 0, attrition_count: 0, retained_count: 0 });
      }
      const entry = map.get(val);
      entry.total_employees += 1;
      if (r.Attrition === "Yes") entry.attrition_count += 1;
      else entry.retained_count += 1;
    });

    const finalize = (entry) => ({
      ...entry,
      attrition_rate_pct: entry.total_employees
        ? Number(((entry.attrition_count / entry.total_employees) * 100).toFixed(2))
        : 0,
    });

    if (orderedKeys) {
      return orderedKeys.map((k) =>
        finalize(map.get(k) || { [key]: k, total_employees: 0, attrition_count: 0, retained_count: 0 })
      );
    }
    return Array.from(map.values())
      .map(finalize)
      .sort((a, b) => b.attrition_rate_pct - a.attrition_rate_pct);
  }

  function histogram(rows, field, bins) {
    return bins.map((b) => ({
      label: b.label,
      count: rows.filter((r) => r[field] >= b.min && r[field] <= b.max).length,
    }));
  }

  function meanOf(rows, field) {
    if (!rows.length) return 0;
    const sum = rows.reduce((acc, r) => acc + (Number(r[field]) || 0), 0);
    return Number((sum / rows.length).toFixed(2));
  }

  function medianOf(nums) {
    if (!nums.length) return 0;
    const sorted = [...nums].sort((a, b) => a - b);
    const mid = Math.floor(sorted.length / 2);
    return sorted.length % 2 !== 0
      ? Number(sorted[mid].toFixed(2))
      : Number(((sorted[mid - 1] + sorted[mid]) / 2).toFixed(2));
  }

  function buildPayloadFromLocal(filters) {
    const allRows = localRows || [];
    const filtered = allRows.filter((r) => {
      if (filters.department !== "All" && r.Department !== filters.department) return false;
      if (filters.age_group !== "All" && r.AgeGroup !== filters.age_group) return false;
      if (filters.job_level !== "All" && String(r.JobLevel) !== String(filters.job_level)) return false;
      if (filters.attrition !== "All" && r.Attrition !== filters.attrition) return false;
      return true;
    });

    const total = filtered.length;
    const leftRows = filtered.filter((r) => r.Attrition === "Yes");
    const retainedRows = filtered.filter((r) => r.Attrition === "No");
    const rate = total ? Number(((leftRows.length / total) * 100).toFixed(2)) : 0;

    const deptNames = Array.from(new Set(filtered.map((r) => r.Department)));
    const deptSalary = deptNames
      .map((dept) => {
        const sub = filtered.filter((r) => r.Department === dept);
        const incomes = sub.map((r) => r.MonthlyIncome);
        return {
          Department: dept,
          avg_income: meanOf(sub, "MonthlyIncome"),
          median_income: medianOf(incomes),
        };
      })
      .sort((a, b) => b.avg_income - a.avg_income);

    const levelSalary = [1, 2, 3, 4, 5].map((lvl) => {
      const sub = filtered.filter((r) => r.JobLevel === lvl);
      return {
        JobLevel: lvl,
        avg_income: meanOf(sub, "MonthlyIncome"),
        median_income: medianOf(sub.map((r) => r.MonthlyIncome)),
        count: sub.length,
      };
    });

    const trainingVsPerf = [1, 2, 3, 4].map((rating) => {
      const sub = filtered.filter((r) => r.PerformanceRating === rating);
      const leftInSub = sub.filter((r) => r.Attrition === "Yes").length;
      return {
        PerformanceRating: rating,
        count: sub.length,
        avg_training_hours: meanOf(sub, "TrainingHoursLastYear"),
        attrition_rate_pct: sub.length ? Number(((leftInSub / sub.length) * 100).toFixed(2)) : 0,
      };
    });

    return {
      dataset_loaded: true,
      filters_applied: filters,
      filter_options: {
        departments: Array.from(new Set(allRows.map((r) => r.Department))).sort(),
        age_groups: ["18-29", "30-39", "40-49", "50+"],
        job_levels: [1, 2, 3, 4, 5],
        attrition: ["Yes", "No"],
      },
      overview: {
        total_employees: total,
        employees_left: leftRows.length,
        employees_retained: retainedRows.length,
        overall_attrition_rate_pct: rate,
        retention_rate_pct: Number((100 - rate).toFixed(2)),
        department_distribution: groupAttrition(filtered, "Department"),
      },
      attrition: {
        overall: { left: leftRows.length, retained: retainedRows.length, attrition_rate_pct: rate },
        by_department: groupAttrition(filtered, "Department"),
        by_age_group: groupAttrition(filtered, "AgeGroup", ["18-29", "30-39", "40-49", "50+"]),
        by_job_level: groupAttrition(filtered, "JobLevel", [1, 2, 3, 4, 5]),
        by_tenure_group: groupAttrition(filtered, "TenureGroup", [
          "0-1 yrs",
          "2-5 yrs",
          "6-10 yrs",
          "11-20 yrs",
          "21+ yrs",
        ]),
      },
      salary: {
        kpis: {
          avg_monthly_income: meanOf(filtered, "MonthlyIncome"),
          median_monthly_income: medianOf(filtered.map((r) => r.MonthlyIncome)),
          avg_income_left: meanOf(leftRows, "MonthlyIncome"),
          avg_income_retained: meanOf(retainedRows, "MonthlyIncome"),
        },
        department_comparison: deptSalary,
        job_level_vs_income: levelSalary,
        salary_distribution: histogram(filtered, "MonthlyIncome", [
          { label: "<=4K", min: 0, max: 4000 },
          { label: "4K-7K", min: 4001, max: 7000 },
          { label: "7K-10K", min: 7001, max: 10000 },
          { label: "10K-14K", min: 10001, max: 14000 },
          { label: "14K-18K", min: 14001, max: 18000 },
          { label: "18K+", min: 18001, max: 10000000 },
        ]),
      },
      satisfaction: {
        kpis: {
          avg_job_satisfaction: meanOf(filtered, "JobSatisfaction"),
          avg_work_life_balance: meanOf(filtered, "WorkLifeBalance"),
          overtime_rate_pct: total
            ? Number(((filtered.filter((r) => r.OverTime === "Yes").length / total) * 100).toFixed(2))
            : 0,
        },
        by_job_satisfaction: groupAttrition(filtered, "JobSatisfaction", [1, 2, 3, 4, 5]),
        by_work_life_balance: groupAttrition(filtered, "WorkLifeBalance", [1, 2, 3, 4]),
        by_overtime: groupAttrition(filtered, "OverTime", ["Yes", "No"]),
      },
      performance: {
        kpis: {
          promotion_rate_pct: total
            ? Number(
                ((filtered.filter((r) => r.PromotionLast5Years === "Yes").length / total) * 100).toFixed(2)
              )
            : 0,
          avg_performance_rating: meanOf(filtered, "PerformanceRating"),
          avg_training_hours: meanOf(filtered, "TrainingHoursLastYear"),
        },
        promotion_history: groupAttrition(filtered, "PromotionLast5Years", ["Yes", "No"]),
        by_performance_rating: groupAttrition(filtered, "PerformanceRating", [1, 2, 3, 4]),
        training_distribution: histogram(filtered, "TrainingHoursLastYear", [
          { label: "0-15h", min: 0, max: 15 },
          { label: "16-30h", min: 16, max: 30 },
          { label: "31-45h", min: 31, max: 45 },
          { label: "46-60h", min: 46, max: 60 },
          { label: "60h+", min: 61, max: 10000 },
        ]),
        training_vs_performance: trainingVsPerf,
      },
      workforce: {
        kpis: {
          total_employees: total,
          avg_age: meanOf(filtered, "Age"),
          avg_distance_from_home: meanOf(filtered, "DistanceFromHome"),
          department_count: deptNames.length,
        },
        age_distribution: histogram(filtered, "Age", [
          { label: "<=25", min: 0, max: 25 },
          { label: "26-30", min: 26, max: 30 },
          { label: "31-35", min: 31, max: 35 },
          { label: "36-40", min: 36, max: 40 },
          { label: "41-45", min: 41, max: 45 },
          { label: "46-50", min: 46, max: 50 },
          { label: "51-55", min: 51, max: 55 },
          { label: "56+", min: 56, max: 120 },
        ]),
        department_distribution: groupAttrition(filtered, "Department"),
        job_level_distribution: groupAttrition(filtered, "JobLevel", [1, 2, 3, 4, 5]),
        distance_distribution: histogram(filtered, "DistanceFromHome", [
          { label: "1-5", min: 0, max: 5 },
          { label: "6-10", min: 5.01, max: 10 },
          { label: "11-20", min: 10.01, max: 20 },
          { label: "21-30", min: 20.01, max: 30 },
          { label: "31-40", min: 30.01, max: 40 },
          { label: "41+", min: 40.01, max: 1000 },
        ]),
        by_commute_band: groupAttrition(filtered, "CommuteBand", [
          "Near (<=10)",
          "Moderate (11-25)",
          "Far (26+)",
        ]),
      },
    };
  }

  async function fetchDashboard(filters) {
    if (localRows) {
      return buildPayloadFromLocal(filters);
    }

    if (window.location.protocol === "file:") {
      return {
        dataset_loaded: false,
        message: "Opened locally via file://. Use 'Upload CSV Dataset' above or run the Flask server.",
      };
    }

    const params = new URLSearchParams({
      department: filters.department,
      age_group: filters.age_group,
      job_level: filters.job_level,
      attrition: filters.attrition,
    });
    const response = await fetch(`/api/dashboard?${params.toString()}`);
    if (!response.ok) {
      throw new Error(`API request failed with status ${response.status}`);
    }
    return response.json();
  }

  async function uploadCsvFile(file) {
    if (window.location.protocol !== "file:") {
      const formData = new FormData();
      formData.append("file", file);
      const response = await fetch("/api/upload", { method: "POST", body: formData });
      if (response.ok) {
        localRows = null;
        return response.json();
      }
    }

    const text = await file.text();
    localRows = parseCsvText(text);
    return { status: "loaded_local", row_count: localRows.length };
  }

  return {
    fetchDashboard,
    uploadCsvFile,
  };
})();
