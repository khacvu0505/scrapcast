// Chart helpers: cut a series to a date range and index it to 100 at the range start, so yard
// prices (nghìn đ/kg) and world prices (USD/t, CNY/t, USD/bbl) can share one axis.
import type { Point } from "./site-data";

export type RangeKey = "1m" | "3m" | "6m" | "ytd" | "all";

export const RANGES: { key: RangeKey; label: string }[] = [
  { key: "1m", label: "1 tháng" },
  { key: "3m", label: "3 tháng" },
  { key: "6m", label: "6 tháng" },
  { key: "ytd", label: "Từ đầu năm" },
  { key: "all", label: "Tất cả" },
];

/** First day (ISO) shown for a range, relative to `today`. */
export function rangeStart(range: RangeKey, today: string): string {
  if (range === "all") return "0000-01-01";
  if (range === "ytd") return `${today.slice(0, 4)}-01-01`;
  const months = { "1m": 1, "3m": 3, "6m": 6 }[range];
  const [y, m, d] = today.split("-").map(Number);
  const target = new Date(Date.UTC(y, m - 1 - months, 1));
  // clamp the day: 31/03 minus 1 month = 28/29 Feb, not 03/03
  const lastDay = new Date(Date.UTC(target.getUTCFullYear(), target.getUTCMonth() + 1, 0)).getUTCDate();
  target.setUTCDate(Math.min(d, lastDay));
  return target.toISOString().slice(0, 10);
}

export interface IndexedPoint {
  x: number; // timestamp
  y: number; // index, 100 = value at the range start
  raw: number; // original value, shown in the tooltip
}

/**
 * ONE common base day for every line on a chart, so "100" means the same date for all of them:
 * the range start, or the first yard price if it comes later (before it the yard has no level).
 */
export function commonBaseDay(start: string, yard: Point[]): string {
  const firstYard = yard[0]?.[0] ?? start;
  return firstYard > start ? firstYard : start;
}

export const ts = (d: string) => Date.parse(`${d}T00:00:00Z`);

const DAY_MS = 86_400_000;

/** About `count` axis ticks between min and max, each exactly at UTC midnight. */
export function midnightTicks(min: number, max: number, count = 5): number[] {
  const first = Math.ceil(min / DAY_MS) * DAY_MS;
  const stepDays = Math.max(1, Math.ceil((max - first) / DAY_MS / count));
  const out: number[] = [];
  for (let t = first; t <= max; t += stepDays * DAY_MS) out.push(t);
  return out;
}

/**
 * Show the points from `start` on, indexed to 100 at the series' base value.
 * - yard (strictBefore=false): its price ON the base day (the yard's own quote).
 * - world (strictBefore=true): the last close strictly BEFORE the base day — what was known when the
 *   yard quoted that morning. Same rule as the evidence table (Python world_moves), so both agree.
 * A series with no base value returns [] — it would otherwise be indexed to a different day and
 * mislead the eye. When the range starts after the series began, a point is added at `start` with
 * the level carried forward, so stepped lines begin at the left edge.
 */
export function indexSeries(points: Point[], start: string, baseDay: string = start, strictBefore = false): IndexedPoint[] {
  const upToBase = points.filter(([d]) => (strictBefore ? d < baseDay : d <= baseDay));
  if (!upToBase.length) return [];
  const base = upToBase[upToBase.length - 1][1];
  if (!base) return [];
  const before = points.filter(([d]) => d <= start);
  const shown = points.filter(([d]) => d > start);
  const lead: Point[] = before.length && start !== "0000-01-01" ? [[start, before[before.length - 1][1]]] : before.slice(-1);
  return [...lead, ...shown].map(([d, v]) => ({ x: ts(d), y: Math.round((v / base) * 10000) / 100, raw: v }));
}
