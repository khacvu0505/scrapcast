// Run with: npm test
import assert from "node:assert/strict";
import { test } from "node:test";
import { sparkBars } from "../src/lib/spark.ts";

test("sparkBars: per-row scale, direction, gaps stay empty", () => {
  const bars = sparkBars([{ day: "2026-12-10", pct: 0.5 }, { day: "2026-12-11", pct: -2 }, { day: "2026-12-12", pct: null }]);
  assert.deepEqual(bars.map((b) => [b.dir, b.h]), [[1, 0.25], [-1, 1], [0, 0]]);
});

test("sparkBars: tiny moves stay small (scale at least 1%)", () => {
  const bars = sparkBars([{ day: "a", pct: 0.1 }, { day: "b", pct: -0.2 }, { day: "c", pct: 0 }]);
  assert.deepEqual(bars.map((b) => [b.dir, b.h]), [[1, 0.1], [-1, 0.2], [0, 0]]);
});
