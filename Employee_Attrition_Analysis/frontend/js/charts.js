/**
 * Reusable Chart.js v4 chart factory with consistent typography, legends, axis labels, and tooltips.
 */
window.DashboardCharts = (() => {
  const instances = new Map();

  const PALETTE = {
    indigo: "#4f46e5",
    indigoSoft: "rgba(79, 70, 229, 0.78)",
    teal: "#0d9488",
    tealSoft: "rgba(13, 148, 136, 0.78)",
    rose: "#e11d48",
    roseSoft: "rgba(225, 29, 72, 0.80)",
    emerald: "#10b981",
    emeraldSoft: "rgba(16, 185, 129, 0.80)",
    amber: "#f59e0b",
    amberSoft: "rgba(245, 158, 11, 0.82)",
    sky: "#0284c7",
    skySoft: "rgba(2, 132, 199, 0.78)",
    violet: "#7c3aed",
    slate: "#64748b",
  };

  const DEPT_COLORS = [
    PALETTE.indigo,
    PALETTE.teal,
    PALETTE.sky,
    PALETTE.amber,
    PALETTE.emerald,
    PALETTE.violet,
    PALETTE.rose,
  ];

  function renderChart(canvasId, config) {
    const canvas = document.getElementById(canvasId);
    if (!canvas || typeof window.Chart === "undefined") return null;

    if (instances.has(canvasId)) {
      instances.get(canvasId).destroy();
    }

    const chart = new window.Chart(canvas.getContext("2d"), config);
    instances.set(canvasId, chart);
    return chart;
  }

  function baseScales(xTitle, yTitle, yMax = undefined) {
    return {
      x: {
        grid: { display: false },
        title: { display: Boolean(xTitle), text: xTitle, font: { size: 11, weight: "600" } },
      },
      y: {
        beginAtZero: true,
        suggestedMax: yMax,
        grid: { color: "rgba(148, 163, 184, 0.18)" },
        title: { display: Boolean(yTitle), text: yTitle, font: { size: 11, weight: "600" } },
      },
    };
  }

  function barChart(canvasId, labels, datasets, { xTitle = "", yTitle = "", stacked = false } = {}) {
    const scales = baseScales(xTitle, yTitle);
    if (stacked) {
      scales.x.stacked = true;
      scales.y.stacked = true;
    }
    return renderChart(canvasId, {
      type: "bar",
      data: { labels, datasets },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        interaction: { mode: "index", intersect: false },
        plugins: {
          legend: { position: "top", labels: { usePointStyle: true, boxWidth: 10 } },
          tooltip: { padding: 10, cornerRadius: 8 },
        },
        scales,
      },
    });
  }

  function doughnutChart(canvasId, labels, values, colors, suffix = "") {
    return renderChart(canvasId, {
      type: "doughnut",
      data: {
        labels,
        datasets: [
          {
            data: values,
            backgroundColor: colors,
            borderWidth: 2,
            borderColor: "#ffffff",
            hoverOffset: 6,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        cutout: "62%",
        plugins: {
          legend: { position: "bottom", labels: { usePointStyle: true, padding: 14 } },
          tooltip: {
            padding: 10,
            callbacks: {
              label: (ctx) => {
                const total = ctx.dataset.data.reduce((a, b) => a + b, 0);
                const val = ctx.parsed;
                const pct = total ? ((val / total) * 100).toFixed(1) : "0.0";
                return ` ${ctx.label}: ${val.toLocaleString()}${suffix} (${pct}%)`;
              },
            },
          },
        },
      },
    });
  }

  function lineChart(canvasId, labels, datasets, { xTitle = "", yTitle = "" } = {}) {
    return renderChart(canvasId, {
      type: "line",
      data: { labels, datasets },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        interaction: { mode: "index", intersect: false },
        plugins: {
          legend: { position: "top", labels: { usePointStyle: true } },
          tooltip: { padding: 10, cornerRadius: 8 },
        },
        scales: baseScales(xTitle, yTitle),
      },
    });
  }

  function mixedBarLineChart(canvasId, labels, barDataset, lineDataset, xTitle, yLeftTitle, yRightTitle) {
    return renderChart(canvasId, {
      type: "bar",
      data: {
        labels,
        datasets: [
          barDataset,
          { ...lineDataset, type: "line", yAxisID: "y1" },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        interaction: { mode: "index", intersect: false },
        plugins: {
          legend: { position: "top", labels: { usePointStyle: true } },
          tooltip: { padding: 10, cornerRadius: 8 },
        },
        scales: {
          x: {
            grid: { display: false },
            title: { display: true, text: xTitle, font: { size: 11, weight: "600" } },
          },
          y: {
            beginAtZero: true,
            position: "left",
            grid: { color: "rgba(148, 163, 184, 0.18)" },
            title: { display: true, text: yLeftTitle, font: { size: 11, weight: "600" } },
          },
          y1: {
            beginAtZero: true,
            position: "right",
            grid: { drawOnChartArea: false },
            title: { display: true, text: yRightTitle, font: { size: 11, weight: "600" } },
          },
        },
      },
    });
  }

  return {
    PALETTE,
    DEPT_COLORS,
    barChart,
    doughnutChart,
    lineChart,
    mixedBarLineChart,
  };
})();
