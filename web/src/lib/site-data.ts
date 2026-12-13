// Types + loader for data/site-data.json, written daily by the Python pipeline
// (scrapcast/web_data.py, schema_version 3 or 4). Python computes every number; this app only displays.
import { readFileSync } from "node:fs";
import path from "node:path";

export type Point = [day: string, value: number];

export interface WorldSeries {
  label: string;
  unit: string;
  chained: boolean; // SHFE: continuous level across contract rolls
  points: Point[];
}

export interface SinceLast {
  pct: number | null; // world move since the item's last yard price (null = unknown)
  fx_included: boolean;
  reason: string;
  signal: -1 | 0 | 1; // only non-zero when |pct| >= threshold
  latest: { day: string; value: number; unit: string; vnd: number | null } | null;
}

export interface Evidence {
  changes: number;
  targets: [number, number];
  match: [number, number];
  window_match: [number, number];
  lag: { median: number; min: number; max: number } | null;
  by_source: Record<string, [number, number]>;
}

export interface Interval {
  prev_day: string;
  day: string;
  prev_price: number;
  price: number;
  change_pct: number;
  world_pct: number | null;
  world_reason: string;
  fx_included: boolean;
  window_pct: number | null;
  match: boolean | null;
  window_match: boolean | null;
  lag_days: number | null;
}

export interface SignalOutcome {
  h: number;
  // no_quote = no new yard price within h days; unknown = world move was "?" that day;
  // base_changed = the Sheet price behind the signal was corrected/entered late. None of these are counted.
  status: "scored" | "no_quote" | "unknown" | "base_changed";
  yard_change_pct?: number;
  actual?: -1 | 0 | 1;
  correct?: boolean;
  baseline_correct?: boolean;
}

export interface LoggedSignal {
  date: string;
  world_pct: number | null;
  signal: -1 | 0 | 1;
  yard_price: number;
  outcomes: Record<string, SignalOutcome | null>; // null = day + h not reached yet
}

/** Counted per EPISODE (a situation repeated on several days counts once), not per day. */
export interface HorizonScore {
  n: number; // scored episodes (with a new yard quote)
  correct: number;
  baseline: number; // "no change" correct on the same n episodes
  signals: number; // episodes with a ±signal
  signal_hits: number;
  signal_baseline: number; // "no change" correct on those same signal episodes
  no_quote: number;
  excluded: number; // unknown world move or corrected base
}

export interface MarketRow {
  key: string;
  label: string;
  unit: string;
  day: string;
  value: number;
  moves: Record<string, number | null>; // % over the last N data points; null = unknown (gap)
  fx_included: boolean;
  used_for?: { main: string[]; check: string[] }; // groups using it as main driver / only to cross-check (absent in older data)
  daily?: { day: string; pct: number | null }[]; // phase 19: last 10 sessions, oldest first, each vs the one before (VND)
}

/** Another yard's quotes for the same item (phase 15): comparison only, never mixed into our yard's series. */
export interface OtherYard {
  source: string; // short label, e.g. "Hoàng Huân"
  last_day: string;
  last_price: number;
  prev_day: string | null;
  prev_price: number | null;
  change_pct: number | null; // vs THAT yard's own previous quote
  yard?: Point[]; // full history (item pages only)
}

export interface Item {
  item: string;
  slug: string;
  driver: string | null;
  crosses: string[];
  unit: string;
  last_price: number;
  last_day: string;
  n_prices: number;
  yard: Point[];
  since_last?: SinceLast;
  evidence?: Evidence;
  intervals: Interval[];
  signals: LoggedSignal[];
  horizon_scores: Record<string, HorizonScore>;
  others?: OtherYard[];
}

export interface SourceStatus {
  source: string;
  status: string;
  run_at: string;
  state: "fresh" | "late" | "failed";
}

// ---- groups (phase 09, scrapcast/group_data.py): every number and sentence comes from Python ----

/** up/down: world moved >= threshold; watch: same, but the horizon is shorter than the yard's usual lag;
 *  lean: 1–2%; quiet: < 1%; unknown: world move not measurable ("?"). */
export type Bucket = "up" | "down" | "watch" | "lean" | "quiet" | "unknown";

/** Strength of the world move vs the mốc (phase 13): nhẹ 1–2%, mạnh ≥ 2%, rất mạnh ≥ the series' own line. */
export type Level = "very_up" | "up" | "lean_up" | "quiet" | "lean_down" | "down" | "very_down" | "unknown";

export interface GroupOutlook {
  bucket: Bucket;
  dir: -1 | 0 | 1;
  level?: Level; // schema 4
  level_label?: string; // "↘ Giảm nhẹ" (label without the "⏱ có thể chưa kịp" part)
  level_note?: string; // "−1,4% → nhẹ. Nhẹ 1–2%, mạnh từ 2%, rất mạnh từ 8,1% (…)."
  label: string; // "↘ Giảm nhẹ", "▼ Giảm mạnh · ⏱ có thể chưa kịp"
  short: string; // for the one-sentence answer
  note: string;
  why: string;
  quiet: string; // reason, only for quiet / unknown
  gap?: string; // phase 16: "còn 0,3% nữa là ↓ giảm" — empty when unknown or already a ↑/↓ call (absent in older data)
  expect_days?: [string, string] | null; // phase 17: same range as data (Telegram text)
  expect?: string; // phase 18: "vựa có thể đổi khoảng 21/12–24/12 (độ trễ đo từ 2 lần)" — only with a ↑/↓ call and a measured lag
  facts: { world: string; fx: string; lag: string; hist: string }; // fx: "USD −1,6% · tỷ giá +0,2%" or ""
}

export interface GroupStats {
  yard_pct: number | null; // group yard index change (median of re-quoted items)
  yard_from: string | null; // no quote before the period start: measured from this first quote inside
  world_pct: number | null; // in VND when FX history exists
  world_from: string | null; // world series starts inside the period
  world_fx: boolean; // false = % in the series' own currency (no recent FX rate)
  world_src_pct: number | null; // same move in USD / CNY (null when not in VND)
  world_fx_pct: number | null; // exchange-rate part: (1 + world_pct) = (1 + src)(1 + fx)
  change_days: number;
}

export interface ChartSummary {
  quotes: number; // main item quotes inside the period
  yard_first: number | null;
  yard_last: number | null;
  yard_pct: number | null; // main item, null with fewer than 2 quotes
  world_first: number | null; // in the series' own unit, as drawn
  world_last: number | null;
  world_pct: number | null;
  world_from: string | null;
  direction: BandKind | null;
}

export interface GroupPeriod extends GroupStats {
  label: string;
  start: string;
  end: string;
  prev_start: string;
  prev: GroupStats;
  chart: ChartSummary;
}

/** unknown: world "?"; flat: world < 1%; yard_flat: world moved but the yard did not (< 0,5%). */
export type BandKind = "same" | "opp" | "flat" | "yard_flat" | "unknown";

export interface Band {
  from: string; // previous quote day (the numbers cover from → to)
  to: string;
  world_pct: number | null;
  yard_pct: number;
  kind: BandKind;
}

export interface GroupItemRow {
  item: string;
  slug: string;
  unit: string;
  last_day: string;
  last_price: number;
  prev_price: number | null;
  change_pct: number | null;
  others?: OtherYard[];
}

// ---- prediction history (phase 13, scrapcast/history.py) ----

/** The call the page showed one morning (main item): world move vs the mốc in force that day. */
export interface HistoryCall {
  day: string;
  base_day: string; // mốc = where the world move is measured from (phase 18: last price change, max 14 days back)
  base_kind?: "change" | "first" | "cap";
  base_price: number;
  pct: number | null; // VND
  src: number | null; // same move in USD / CNY
  fx: number | null; // exchange-rate part
  level: Level;
  label: string;
  logged: boolean; // true = "bot đã ghi" (data/signals.csv), false = "tính lại"
}

export interface HistoryRow {
  day: string; // the yard quote being scored
  price: number;
  prev_day: string;
  prev_price: number;
  call_day: string; // exactly N days before
  call: HistoryCall | null;
  status: "scored" | "none" | "unknown";
  yard_pct: number | null; // call.base_price -> price
  actual: -1 | 0 | 1 | null;
  ok: boolean | null;
  verdict: string;
}

export interface HistorySummary { n: number; right: number; hold: number; marks: boolean[]; target: number }

export interface HistoryWaiting {
  last_day: string;
  last_price: number;
  tomorrow: string;
  call_day: string; // the call a quote tomorrow would be scored on
  call: HistoryCall | null;
  hint: { pct: number | null; tone: "same" | "opp" | "flat" | "moved" | "unknown"; text: string } | null;
  today_call: HistoryCall;
  scored_if: string; // today's call is scored if the yard quotes on this day
}

export interface GroupHistory {
  first_quote: string;
  rows: Record<string, HistoryRow[]>; // key = horizon; newest first
  summary: Record<string, HistorySummary>;
  waiting: Record<string, HistoryWaiting | null>;
  recent: {
    base: { day: string; value: number } | null; // mốc session = last session before the base day
    quote_day: string; // phase 18: the base day (last price change, max 14 days back); before: the last quote
    base_text?: string; // phase 18: "lúc vựa đổi giá 05/12" / "29/11, 14 ngày trước"
    points: { day: string; value: number; pct: number | null; base: boolean }[];
  };
  logged_from: string | null;
}

export interface Group {
  key: string;
  name: string;
  driver: string;
  world_label: string;
  world_unit: string;
  main: string; // main item = the one quoted most often; the group follows it
  main_slug: string;
  unit: string;
  since: {
    pct: number | null; fx_included: boolean; reason: string; day: string; // day = base day (phase 18)
    pct_src: number | null; fx_pct: number | null; fx_note: string; // fx_note: "USD −1,1% · tỷ giá −0,4%" or ""
    // phase 18: measured from the last price CHANGE (max 14 days back), not from the last quote
    kind?: "change" | "first" | "cap" | null; last_quote?: string; text?: string; // text: "lúc vựa đổi giá 05/12"
  };
  outlook: Record<string, GroupOutlook>; // key = horizon in days
  lag: { median: number; min: number; max: number } | null;
  match: [number, number];
  trust: { n: number; target: number; level: string };
  /** phase 16 "Nên xem lại": day = ISO morning or null (Nhớt: after the next EIA release); when = "sáng thứ Năm 17/12"
   *  or ""; text = when + why. Absent in older data. */
  recheck?: { day: string | null; when: string; text: string };
  track: Record<string, HorizonScore>;
  bands: Band[];
  items: GroupItemRow[];
  periods: Record<string, GroupPeriod>; // keys: see PERIOD_KEYS in lib/group-view.ts
  strong?: { pct: number; n: number; from: string; window: number } | null; // schema 4: "rất mạnh" line
  history?: GroupHistory; // schema 4
}

export interface SiteData {
  schema_version: 3 | 4;
  lean_pct: number;
  groups: Group[];
  horizons: number[];
  market: MarketRow[];
  generated_at: string;
  today: string;
  threshold_pct: number;
  skipped_count: number;
  sources: SourceStatus[];
  items: Item[];
  world_series: Record<string, WorldSeries>;
}

let cache: SiteData | null = null;

/** Read at build time (server components only). The JSON sits in ../data next to the Python code;
 *  SITE_DATA_FILE overrides the path (used to test builds with other data, e.g. an empty Sheet). */
export function getSiteData(): SiteData {
  if (cache) return cache;
  const file = process.env.SITE_DATA_FILE || path.join(process.cwd(), "..", "data", "site-data.json");
  const data = JSON.parse(readFileSync(file, "utf-8")) as SiteData;
  if (data.schema_version !== 3 && data.schema_version !== 4) {
    throw new Error(`site-data.json schema_version ${data.schema_version} is not supported`);
  }
  cache = data;
  return data;
}

export function getItem(slug: string): Item | undefined {
  return getSiteData().items.find((i) => i.slug === slug);
}
