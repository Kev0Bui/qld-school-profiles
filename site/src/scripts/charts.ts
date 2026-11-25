/**
 * Initialise every chart on the page from the JSON payloads emitted by
 * TrendChart.astro.
 */

import {
  Chart,
  LineController,
  LineElement,
  PointElement,
  LinearScale,
  CategoryScale,
  Tooltip,
  Legend,
  Filler,
} from "chart.js";

Chart.register(
  LineController,
  LineElement,
  PointElement,
  LinearScale,
  CategoryScale,
  Tooltip,
  Legend,
  Filler,
);

interface Payload {
  years: number[];
  series: { label: string; values: (number | null)[] }[];
  unit: string;
  format: "integer" | "percent";
}

const palette = [
  "#1a5bb8",
  "#b8551a",
  "#1c6a3a",
  "#7a1ab8",
  "#b81a5b",
  "#8a5300",
];

function styleFor(root: HTMLElement) {
  const styles = getComputedStyle(root);
  return {
    text: styles.getPropertyValue("--fg").trim() || "#141821",
    muted: styles.getPropertyValue("--fg-muted").trim() || "#51576a",
    border: styles.getPropertyValue("--border").trim() || "#e3e5ea",
  };
}

function initChart(canvas: HTMLCanvasElement) {
  const script = document.getElementById(`${canvas.id}-data`);
  if (!(script instanceof HTMLScriptElement)) return;
  const payload = JSON.parse(script.textContent ?? "{}") as Payload;
  const { years, series, unit, format } = payload;
  const root = document.documentElement;
  const theme = styleFor(root);

  const datasets = series.map((s, idx) => ({
    label: s.label,
    data: s.values.map((v) => (v === null ? null : v)),
    borderColor: palette[idx % palette.length],
    backgroundColor: palette[idx % palette.length] + "22",
    pointBackgroundColor: palette[idx % palette.length],
    spanGaps: false,
    tension: 0.2,
    borderWidth: 2,
  }));

  new Chart(canvas, {
    type: "line",
    data: {
      labels: years.map(String),
      datasets,
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      interaction: { mode: "index", intersect: false },
      plugins: {
        legend: {
          display: datasets.length > 1,
          labels: { color: theme.text, boxWidth: 10 },
        },
        tooltip: {
          callbacks: {
            label(ctx) {
              const v = ctx.parsed.y;
              if (v === null || v === undefined) return `${ctx.dataset.label}: —`;
              const num = format === "percent" ? `${v.toFixed(1)}%` : v;
              return `${ctx.dataset.label}: ${num}${format !== "percent" ? ` ${unit}` : ""}`;
            },
          },
        },
      },
      scales: {
        x: {
          ticks: { color: theme.muted },
          grid: { color: theme.border },
        },
        y: {
          ticks: {
            color: theme.muted,
            callback: (v) =>
              format === "percent"
                ? `${v}%`
                : Intl.NumberFormat("en-AU").format(Number(v)),
          },
          grid: { color: theme.border },
          beginAtZero: format === "percent" ? false : true,
          suggestedMax: format === "percent" ? 100 : undefined,
        },
      },
    },
  });
}

document
  .querySelectorAll<HTMLCanvasElement>("canvas[id]")
  .forEach((c) => initChart(c));
