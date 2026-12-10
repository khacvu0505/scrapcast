// Run with: npm test   (Node's built-in test runner, TypeScript types stripped natively)
import assert from "node:assert/strict";
import { test } from "node:test";
import { commonBaseDay, indexSeries, midnightTicks, rangeStart } from "../src/lib/chart-index.ts";
import type { Point } from "../src/lib/site-data.ts";

const ys = (pts: { y: number }[]) => pts.map((p) => p.y);

test("all lines share one base day: range start, or the first yard price if later", () => {
  const yard: Point[] = [["2026-11-19", 55], ["2026-11-27", 52]];
  assert.equal(commonBaseDay("2026-09-10", yard), "2026-11-19");
  assert.equal(commonBaseDay("2026-11-20", yard), "2026-11-20");
});

test("world line is 100 on the common base day, not at the range start", () => {
  const world: Point[] = [["2026-09-10", 120], ["2026-11-19", 100], ["2026-11-27", 95]];
  const pts = indexSeries(world, "2026-09-10", "2026-11-19");
  assert.deepEqual(ys(pts), [120, 100, 95]);           // 120 before the base, 100 on it, -5% after
  assert.equal(pts[0].raw, 120);                        // tooltip keeps the real value
});

test("a series without data on or before the base day is not drawn", () => {
  const shfe: Point[] = [["2026-12-07", 20340], ["2026-12-09", 20040]];
  assert.deepEqual(indexSeries(shfe, "2026-09-10", "2026-11-19"), []);
});

test("stepped yard line starts at the left edge with the carried-forward level", () => {
  const yard: Point[] = [["2026-10-01", 50], ["2026-12-05", 53]];
  const pts = indexSeries(yard, "2026-11-10", "2026-11-10");
  assert.equal(pts[0].x, Date.parse("2026-11-10T00:00:00Z"));
  assert.deepEqual(ys(pts), [100, 106]);
});

test("'all' range shows every point from the first one", () => {
  const yard: Point[] = [["2026-10-01", 50], ["2026-12-05", 55]];
  const start = rangeStart("all", "2026-12-10");
  assert.deepEqual(ys(indexSeries(yard, start, commonBaseDay(start, yard))), [100, 110]);
});

test("axis ticks fall exactly on midnight and stay inside the range", () => {
  const ticks = midnightTicks(Date.parse("2026-11-10T00:00:00Z"), Date.parse("2026-12-10T00:00:00Z"));
  assert.ok(ticks.length >= 4 && ticks.length <= 7);
  assert.ok(ticks.every((t) => t % 86_400_000 === 0));
  assert.equal(ticks[0], Date.parse("2026-11-10T00:00:00Z"));
  assert.ok(ticks.at(-1)! <= Date.parse("2026-12-10T00:00:00Z"));
});

test("range starts, clamped at month end", () => {
  assert.equal(rangeStart("3m", "2026-12-10"), "2026-09-10");
  assert.equal(rangeStart("ytd", "2026-12-10"), "2026-01-01");
  assert.equal(rangeStart("1m", "2027-03-31"), "2027-02-28");
  assert.equal(rangeStart("1m", "2028-03-31"), "2028-02-29");
  assert.equal(rangeStart("6m", "2026-08-31"), "2026-02-28");
});

test("world line uses the close strictly before the yard day (matches the evidence table)", () => {
  // real LME 3M closes around the Nhôm quote of 19/11 (evidence table: -1.55% for 19/11 -> 27/11)
  const lme: Point[] = [["2026-11-18", 2865], ["2026-11-19", 2845], ["2026-11-26", 2820.5]];
  const pts = indexSeries(lme, "2026-09-10", "2026-11-19", true);
  assert.equal(pts.at(-1)?.y, 98.45);                   // 2820.5 / 2865, not 2820.5 / 2845 (= 99.14)
  assert.deepEqual(indexSeries([["2026-11-19", 2845]], "2026-09-10", "2026-11-19", true), []); // nothing before
});
