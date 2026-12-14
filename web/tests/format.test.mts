// Run with: npm test
import assert from "node:assert/strict";
import { test } from "node:test";
import { dmFor } from "../src/lib/format.ts";

test("dmFor: year shown only when the day is in another year than the reference (12 tháng)", () => {
  assert.equal(dmFor("2026-03-05", "2026-12-14"), "05/03");
  assert.equal(dmFor("2025-12-14", "2026-12-14"), "14/12/2025");
});
