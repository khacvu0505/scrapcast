// Display helpers for the group page (phase 09). Python computes every number and sentence
// (scrapcast/group_data.py); this file only sorts, filters by date and lays out the chart.
import type { Band, Bucket, Group, Point } from "./site-data";

/** JSON keys are sorted alphabetically, so the display order lives here. */
export const PERIOD_KEYS = ["3", "7", "14", "30", "91", "ytd", "365"] as const;
export type PeriodKey = (typeof PERIOD_KEYS)[number];

export type Column = "up" | "down" | "wait" | "quiet";

const COLUMN: Record<Bucket, Column> = { up: "up", down: "down", watch: "wait", lean: "wait", quiet: "quiet", unknown: "quiet" };
// signals and "watch" first, then leans, then nothing
const RANK: Record<Bucket, number> = { up: 0, down: 0, watch: 0, lean: 1, quiet: 2, unknown: 2 };
const TABLE_ORDER: Record<Column, number> = { up: 0, down: 1, wait: 2, quiet: 3 };

export const column = (b: Bucket): Column => COLUMN[b];

/** Horizons for which Python marked the call "⏱ có thể chưa kịp" (signal, but the yard is usually slower than N days). */
export const lateHorizons = (g: Group, horizons: number[]): number[] => horizons.filter((n) => g.outlook[n]?.bucket === "watch");

/** The "why still quiet" text (reason + distance to the 2% line) shared by at least 2 rows of a section, so the panel
 *  says it once above the rows instead of repeating it on each (phase 16). "" when every row has its own. */
export function sharedReason(rows: { quiet?: string; gap?: string }[]): string {
  const key = (o: { quiet?: string; gap?: string }) => [o.quiet, o.gap].filter(Boolean).join(": ");
  const count = new Map<string, number>();
  for (const k of rows.map(key).filter(Boolean)) count.set(k, (count.get(k) ?? 0) + 1);
  const [best, n] = [...count].sort((a, b) => b[1] - a[1])[0] ?? ["", 0];
  return n >= 2 ? best : "";
}

/** Every "Nên xem lại" moment and the groups on it (each group has its own, user 13/12): dated mornings first, earliest
 *  first; an undated one (Nhớt: after the next EIA number) keeps its own text and goes last. Groups without one are left out. */
export function lookList(groups: Group[]): { day: string | null; when: string; names: string[] }[] {
  const rows: { day: string | null; when: string; names: string[] }[] = [];
  for (const g of groups) {
    const r = g.recheck;
    if (!r) continue;
    const when = r.day ? r.when : r.text;
    const row = rows.find((x) => x.day === r.day && x.when === when);
    if (row) row.names.push(g.name);
    else rows.push({ day: r.day, when, names: [g.name] });
  }
  return rows.sort((a, b) => (a.day ?? "9999") < (b.day ?? "9999") ? -1 : (a.day ?? "9999") > (b.day ?? "9999") ? 1 : 0);
}

/** Groups in outlook order for horizon h (stable: same rank keeps the config order). */
export function byOutlook(groups: Group[], h: number): Group[] {
  return [...groups].sort((a, b) => RANK[a.outlook[h].bucket] - RANK[b.outlook[h].bucket]);
}

/** Table order: up → down → watch/lean → nothing. */
export function byColumn(groups: Group[], h: number): Group[] {
  return [...groups].sort((a, b) => TABLE_ORDER[column(a.outlook[h].bucket)] - TABLE_ORDER[column(b.outlook[h].bucket)]);
}

export interface Headline {
  up: string[];
  down: string[];
  watch: { name: string; short: string }[];
  quiet: { reason: string; names: string[] }[]; // one line per reason
}

/** Parts of the one-sentence answer + the "nothing yet" lines, for horizon h. */
export function headline(groups: Group[], h: number): Headline {
  const out: Headline = { up: [], down: [], watch: [], quiet: [] };
  for (const g of byOutlook(groups, h)) {
    const o = g.outlook[h];
    const col = column(o.bucket);
    if (col === "up") out.up.push(g.name);
    else if (col === "down") out.down.push(g.name);
    else if (col === "wait") out.watch.push({ name: g.name, short: o.short });
    else {
      const line = out.quiet.find((q) => q.reason === o.quiet);
      if (line) line.names.push(g.name);
      else out.quiet.push({ reason: o.quiet, names: [g.name] });
    }
  }
  return out;
}

export const addDays = (day: string, n: number) => {
  const t = new Date(`${day}T00:00:00Z`);
  t.setUTCDate(t.getUTCDate() + n);
  return t.toISOString().slice(0, 10);
};

/** Bands that end inside (start, end]. `drawFrom` cuts the shaded area at the period start; `from`
 *  stays the real previous quote day, because the numbers cover the whole interval. */
export function bandsIn(bands: Band[], start: string, end: string): (Band & { drawFrom: string })[] {
  return bands.filter((b) => b.to > start && b.to <= end).map((b) => ({ ...b, drawFrom: b.from < start ? start : b.from }));
}

export interface Quote {
  x: string; // where the dot is drawn
  day: string; // the real quote day
  price: number;
  carried: boolean; // quoted before the period: drawn hollow at the left edge
}

/** Main item quotes to draw: the last one on/before `start` (carried in) + those inside (start, end]. */
export function quotesIn(yard: Point[], start: string, end: string): Quote[] {
  const carry = [...yard].reverse().find(([d]) => d <= start);
  const inside = yard.filter(([d]) => d > start && d <= end);
  return [
    ...(carry ? [{ x: start, day: carry[0], price: carry[1], carried: carry[0] < start }] : []),
    ...inside.map(([d, p]) => ({ x: d, day: d, price: p, carried: false })),
  ];
}

const daysBetween = (a: string, b: string) => Math.round((Date.parse(b) - Date.parse(a)) / 86_400_000);

/** How many "coming days" the chart shows after `end`: up to this group's "Nên xem lại" day (+1 so that day is not
 *  on the edge); without one, as long as the period itself (3-day view → 3); never more than `cap`, at least 1. */
export function aheadDays(start: string, end: string, recheckDay: string | null | undefined, cap: number): number {
  const n = recheckDay && recheckDay > end ? daysBetween(end, recheckDay) + 1 : daysBetween(start, end);
  return Math.max(1, Math.min(n, cap));
}

/** The world series has no point for `end` (exchange closed, or the number is not out yet): the stretch from its last
 *  point up to `end`, at that same value — drawn dashed, it adds no new number. Null when the series is up to date. */
export function staleTail(points: Point[], start: string, end: string): { from: string; to: string; y: number } | null {
  let last: Point | null = null;
  for (const p of points) {
    if (p[0] > end) break;
    last = p;
  }
  if (!last || last[0] >= end) return null;
  return { from: last[0] < start ? start : last[0], to: end, y: last[1] };
}

/** Last value on or before `day`. */
export function valueAt(points: Point[], day: string): number | null {
  let v: number | null = null;
  for (const [d, x] of points) {
    if (d > day) break;
    v = x;
  }
  return v;
}

/**
 * Y axis for the world line: round numbers, room on top for the price labels, and at least ±4%
 * around the middle so a 0,4% move does not look like a crash (user 10/12, Sắt chart).
 */
export function yRange(values: number[]): { min: number; max: number } | null {
  if (!values.length) return null;
  let lo = Math.min(...values);
  let hi = Math.max(...values);
  const mid = (lo + hi) / 2;
  if (hi - lo < mid * 0.08) {
    lo = mid * 0.96;
    hi = mid * 1.04;
  }
  const pad = (hi - lo) * 0.08;
  const top = hi + (hi - lo) * 0.35 + pad;
  const step = 10 ** Math.floor(Math.log10(Math.max(top - lo, 1e-9))) / 2;
  return { min: Math.floor((lo - pad) / step) * step, max: Math.ceil(top / step) * step };
}

/** Labels of dots closer than `gap` px are merged into one "a → b" label. */
export function clusterByGap<T extends { px: number }>(pts: T[], gap = 40): T[][] {
  const out: T[][] = [];
  for (const p of pts) {
    const last = out[out.length - 1];
    if (last && p.px - last[last.length - 1].px < gap) last.push(p);
    else out.push([p]);
  }
  return out;
}

/** Y range for the part of a line visible between xMin and xMax (timestamps), including the last point
 *  before xMin (the line enters from there). Same rules as yRange (±4% minimum, room for labels). */
export function visibleYRange(pts: { x: number; y: number }[], xMin: number, xMax: number) {
  const inside = pts.filter((p) => p.x >= xMin && p.x <= xMax).map((p) => p.y);
  const before = pts.filter((p) => p.x < xMin).at(-1);
  return yRange(before ? [before.y, ...inside] : inside);
}
