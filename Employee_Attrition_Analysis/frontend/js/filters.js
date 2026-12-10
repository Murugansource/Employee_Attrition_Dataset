/**
 * Global dashboard filter state management (Department, Age Group, Job Level, Attrition).
 */
window.DashboardFilters = (() => {
  const state = {
    department: "All",
    age_group: "All",
    job_level: "All",
    attrition: "All",
  };

  function getState() {
    return { ...state };
  }

  function populateDepartments(departments = []) {
    const select = document.getElementById("filterDepartment");
    if (!select) return;
    const current = state.department;
    const options = ["All", ...departments];
    select.innerHTML = options
      .map((opt) => `<option value="${opt}">${opt === "All" ? "All Departments" : opt}</option>`)
      .join("");
    if (options.includes(current)) {
      select.value = current;
    } else {
      state.department = "All";
      select.value = "All";
    }
  }

  function updateBadge() {
    const badge = document.getElementById("activeFilterBadge");
    if (!badge) return;
    const activeCount = Object.values(state).filter((val) => val !== "All").length;
    badge.textContent = activeCount === 0 ? "No Filters" : `${activeCount} Active`;
  }

  function bindEvents(onChange) {
    const bindings = [
      ["filterDepartment", "department"],
      ["filterAgeGroup", "age_group"],
      ["filterJobLevel", "job_level"],
      ["filterAttrition", "attrition"],
    ];

    bindings.forEach(([elementId, key]) => {
      const el = document.getElementById(elementId);
      if (!el) return;
      el.addEventListener("change", () => {
        state[key] = el.value;
        updateBadge();
        onChange(getState());
      });
    });

    const resetBtn = document.getElementById("resetFiltersBtn");
    if (resetBtn) {
      resetBtn.addEventListener("click", () => {
        Object.keys(state).forEach((k) => {
          state[k] = "All";
        });
        bindings.forEach(([elementId]) => {
          const el = document.getElementById(elementId);
          if (el) el.value = "All";
        });
        updateBadge();
        onChange(getState());
      });
    }

    updateBadge();
  }

  return {
    getState,
    populateDepartments,
    bindEvents,
  };
})();
