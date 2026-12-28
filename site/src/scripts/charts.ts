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
  Filler,
} from "chart.js";
import { MARKERS } from "../data/chart-markers";

Chart.register(
  LineController,
  LineElement,
  PointElement,
  LinearScale,
  CategoryScale,
  Tooltip,
  Filler,
);

interface Payload {
  years: number[];
  series: { label: string; values: (number | null)[] }[];
  unit: string;
  format: "integer" | "percent";
}

const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)").matches;

function styleFor(root: HTMLElement) {
  const styles = getComputedStyle(root);
  return {
    muted: styles.getPropertyValue("--fg-muted").trim() || "#51576a",
    border: styles.getPropertyValue("--border").trim() || "#e3e5ea",
    lines: MARKERS.map((_, i) => styles.getPropertyValue(`--series-${i + 1}`).trim()),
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
    label: s.label.replace(/\.$/, ""),
    data: s.values.map((v) => (v === null ? null : v)),
    borderColor: theme.lines[idx],
    backgroundColor: theme.lines[idx],
    pointStyle: MARKERS[idx].shape,
    pointRadius: 5,
    pointHoverRadius: 7,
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
      animation: reducedMotion ? false : undefined,
      maintainAspectRatio: false,
      interaction: { mode: "index", intersect: false },
      plugins: {
        tooltip: {
          usePointStyle: true,
          callbacks: {
            label(ctx) {
              const v = ctx.parsed.y;
              if (v === null || v === undefined) return `${ctx.dataset.label}: —`;
              const num = format === "percent" ? `${v.toFixed(1)}%` : v;
              // On a phone the labels don't fit, and the marker already says which line it is.
              if (datasets.length > 1 && ctx.chart.width < 600) return ` ${num}`;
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
