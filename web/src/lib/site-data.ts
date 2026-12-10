// Types + loader for data/site-data.json, written daily by the Python pipeline
// (scrapcast/web_data.py, schema_version 1). Python computes every number; this app only displays.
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
}

export interface SourceStatus {
  source: string;
  status: string;
  run_at: string;
  state: "fresh" | "late" | "failed";
}

export interface SiteData {
  schema_version: 2;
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
  if (data.schema_version !== 2) {
    throw new Error(`site-data.json schema_version ${data.schema_version} is not supported`);
  }
  cache = data;
  return data;
}

export function getItem(slug: string): Item | undefined {
  return getSiteData().items.find((i) => i.slug === slug);
}
