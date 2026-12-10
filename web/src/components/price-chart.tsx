"use client";

import { Chart as ChartJS, Legend, LinearScale, LineElement, PointElement, Tooltip } from "chart.js";
import { useMemo, useState } from "react";
import { Line } from "react-chartjs-2";
import { commonBaseDay, indexSeries, midnightTicks, RANGES, rangeStart, ts, type RangeKey } from "@/lib/chart-index";
import { dm, dmy, num } from "@/lib/format";
import type { Point } from "@/lib/site-data";
import { useThemeKey } from "@/lib/use-theme-key";

ChartJS.register(LinearScale, PointElement, LineElement, Tooltip, Legend);

export interface ChartSeries {
  key: string;
  label: string;
  unit: string;
  points: Point[];
}

function readColors() {
  const css = getComputedStyle(document.documentElement);
  const v = (name: string) => css.getPropertyValue(name).trim();
  return { accent: v("--accent"), fg2: v("--fg2"), grid: v("--line"), lines: [v("--line1"), v("--line2"), v("--line3")] };
}

/** Yard price (stepped) vs world series, all indexed to 100 at the start of the chosen range. */
export function PriceChart({ yard, yardUnit, world, today, height = 260 }: {
  yard: Point[]; yardUnit: string; world: ChartSeries[]; today: string; height?: number;
}) {
  const [range, setRange] = useState<RangeKey>("3m");
  const themeKey = useThemeKey();
  // Colours come from CSS variables, so they are re-read whenever the theme changes.
  const colors = useMemo(() => (themeKey === "server" ? null : readColors()), [themeKey]);

  const start = rangeStart(range, today);
  const baseDay = commonBaseDay(start, yard); // "100" = this date for every line
  const data = useMemo(() => {
    if (!colors) return null;
    const datasets = [
      { label: "Giá vựa", unit: yardUnit, data: indexSeries(yard, start, baseDay), stepped: true as const,
        borderColor: colors.accent, backgroundColor: colors.accent, pointRadius: 3, borderWidth: 2 },
      // world: base = last close strictly before the base day (known when the yard quoted)
      ...world.map((s, i) => ({ label: s.label, unit: s.unit, data: indexSeries(s.points, start, baseDay, true), stepped: false as const,
        borderColor: colors.lines[i % 3], backgroundColor: colors.lines[i % 3], pointRadius: 0, borderWidth: 1.5 })),
    ].filter((d) => d.data.length);
    // x axis = the chosen range (start -> today); "all" starts at the earliest point shown
    const firstX = Math.min(...datasets.flatMap((d) => d.data.map((p) => p.x)));
    const xMin = start === "0000-01-01" ? firstX : ts(start);
    return { datasets, xMin, xMax: ts(today) };
  }, [colors, yard, yardUnit, world, start, baseDay, today]);

  return (
    <div>
      <div className="mb-2 flex flex-wrap gap-1" role="group" aria-label="Khoảng thời gian">
        {RANGES.map((r) => (
          <button key={r.key} type="button" onClick={() => setRange(r.key)} aria-pressed={range === r.key}
            className={`min-h-11 rounded-lg border px-3 text-xs ${range === r.key ? "border-accent font-semibold text-accent" : "border-line text-fg2"}`}>
            {r.label}
          </button>
        ))}
      </div>
      <div style={{ height }} className="relative">
        {data && colors && (
          <Line
            aria-label={`Biểu đồ giá vựa và giá thế giới, chỉ số 100 = ngày ${dm(baseDay === "0000-01-01" ? today : baseDay)}`}
            data={{ datasets: data.datasets }}
            options={{
              maintainAspectRatio: false, animation: false, parsing: false,
              interaction: { mode: "nearest", intersect: false },
              plugins: {
                legend: { labels: { color: colors.fg2, boxWidth: 10, font: { size: 11 } } },
                tooltip: { callbacks: {
                  title: (items) => dmy(new Date(items[0].parsed.x as number).toISOString().slice(0, 10)),
                  label: (c) => {
                    const p = c.raw as { raw: number; y: number };
                    const unit = (c.dataset as { unit?: string }).unit ?? "";
                    return `${c.dataset.label}: ${num(p.raw, 2)} ${unit} (chỉ số ${num(p.y)})`;
                  },
                } },
              },
              scales: {
                x: { type: "linear", min: data.xMin, max: data.xMax,
                  // ticks exactly at UTC midnight, so a point sits on the date its label says
                  afterBuildTicks: (axis) => { axis.ticks = midnightTicks(axis.min, axis.max).map((value) => ({ value })); },
                  ticks: { color: colors.fg2, callback: (v) => dm(new Date(Number(v)).toISOString().slice(0, 10)) },
                  grid: { color: colors.grid } },
                y: { ticks: { color: colors.fg2 }, grid: { color: colors.grid },
                  title: { display: true, text: "chỉ số", color: colors.fg2, font: { size: 11 } } },
              },
            }}
          />
        )}
      </div>
    </div>
  );
}
