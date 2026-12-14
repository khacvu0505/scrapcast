// Run with: npm test
import assert from "node:assert/strict";
import { test } from "node:test";
import { addDays, aheadDays, bandsIn, byColumn, clusterByGap, headline, lateHorizons, lookList, quotesIn, sharedReason, staleTail, valueAt, visibleYRange, yRange } from "../src/lib/group-view.ts";
import type { Bucket, Group, GroupOutlook, Point } from "../src/lib/site-data.ts";

const out = (bucket: Bucket, extra: Partial<GroupOutlook> = {}): GroupOutlook => ({
  bucket, dir: 0, label: "", short: "", note: "", why: "", quiet: "", facts: { world: "", fx: "", lag: "", hist: "" }, ...extra,
});
const group = (name: string, o: GroupOutlook) => ({ name, key: name, outlook: { "3": o } }) as unknown as Group;

test("headline: signals by name, watch/lean with a short reason, nothing grouped by reason", () => {
  const gs = [
    group("Đồng", out("quiet", { quiet: "vựa vừa báo giá hôm nay (10/12)" })),
    group("Nhôm", out("lean", { short: "nghiêng giảm" })),
    group("Nhớt", out("up")),
    group("Sắt", out("quiet", { quiet: "vựa vừa báo giá hôm nay (10/12)" })),
  ];
  const h = headline(gs, 3);
  assert.deepEqual(h.up, ["Nhớt"]);
  assert.deepEqual(h.watch, [{ name: "Nhôm", short: "nghiêng giảm" }]);
  assert.deepEqual(h.quiet, [{ reason: "vựa vừa báo giá hôm nay (10/12)", names: ["Đồng", "Sắt"] }]);
  assert.deepEqual(byColumn(gs, 3).map((g) => g.name), ["Nhớt", "Nhôm", "Đồng", "Sắt"]);
});

test("late horizons: only the ones Python marked 'watch' (yard usually slower than N days)", () => {
  const g = { outlook: { "1": out("watch"), "3": out("watch"), "5": out("watch"), "7": out("watch"), "10": out("down") } } as unknown as Group;
  assert.deepEqual(lateHorizons(g, [1, 3, 5, 7, 10]), [1, 3, 5, 7]);
  const quiet = { outlook: { "1": out("quiet"), "10": out("quiet") } } as unknown as Group;
  assert.deepEqual(lateHorizons(quiet, [1, 10]), []);
  assert.deepEqual(lateHorizons(quiet, [1, 3]), []);                     // missing horizon in old data: not late
});

test("shared reason: said once when ≥ 2 rows have the same reason + gap; rows with their own reason keep it", () => {
  const same = { quiet: "vựa vừa báo giá hôm nay (12/12)", gap: "giá thế giới cần đổi 2%" };
  assert.equal(sharedReason([same, same, { quiet: "chưa đo được" }]), "vựa vừa báo giá hôm nay (12/12): giá thế giới cần đổi 2%");
  assert.equal(sharedReason([same, { quiet: "chưa đo được" }]), "");
  assert.equal(sharedReason([]), "");
});

test("look list: every 'Nên xem lại' moment with its groups, earliest first, undated (Nhớt/EIA) last", () => {
  const g = (name: string, day: string | null, when = "", text = when) => ({ name, recheck: { day, when, text } }) as unknown as Group;
  const eia = "sau lần EIA ra số Brent tới";
  assert.deepEqual(lookList([g("Bình", "2026-12-19", "sáng thứ Bảy 19/12", "sáng thứ Bảy 19/12 — đổi chậm"), g("Nhớt", null, "", eia),
    g("Nhôm", "2026-12-17", "sáng thứ Năm 17/12"), g("Sắt", "2026-12-19", "sáng thứ Bảy 19/12"), g("Đồng", "2026-12-17", "sáng thứ Năm 17/12")]), [
    { day: "2026-12-17", when: "sáng thứ Năm 17/12", names: ["Nhôm", "Đồng"] },
    { day: "2026-12-19", when: "sáng thứ Bảy 19/12", names: ["Bình", "Sắt"] },
    { day: null, when: eia, names: ["Nhớt"] },
  ]);
  assert.deepEqual(lookList([{ name: "old" } as unknown as Group]), []);   // older data without recheck
});

test("bands inside the period; one that starts earlier is only DRAWN from the start", () => {
  const bands = [
    { from: "2026-10-30", to: "2026-11-30", world_pct: -13, yard_pct: 9, kind: "opp" as const },
    { from: "2026-11-30", to: "2026-12-09", world_pct: 2, yard_pct: 2, kind: "same" as const },
  ];
  assert.deepEqual(bandsIn(bands, "2026-11-11", "2026-12-11").map((b) => [b.drawFrom, b.from, b.to]),
    [["2026-11-11", "2026-10-30", "2026-11-30"], ["2026-11-30", "2026-11-30", "2026-12-09"]]);   // text keeps 30/10
  assert.equal(bandsIn(bands, "2026-12-09", "2026-12-11").length, 0);
});

test("quotes: the last one before the period is carried in at the left edge", () => {
  const yard: Point[] = [["2026-10-30", 10.5], ["2026-11-30", 11.5], ["2026-12-09", 12]];
  const q = quotesIn(yard, "2026-11-11", "2026-12-11");
  assert.deepEqual(q.map((x) => [x.x, x.day, x.carried]),
    [["2026-11-11", "2026-10-30", true], ["2026-11-30", "2026-11-30", false], ["2026-12-09", "2026-12-09", false]]);
  assert.equal(quotesIn(yard, "2026-11-30", "2026-12-11")[0].carried, false);   // quoted ON the start day
});

test("value on or before a day, and dates", () => {
  const pts: Point[] = [["2026-12-07", 95], ["2026-12-08", 101]];
  assert.equal(valueAt(pts, "2026-12-07"), 95);
  assert.equal(valueAt(pts, "2026-12-10"), 101);
  assert.equal(valueAt(pts, "2026-12-01"), null);
  assert.equal(addDays("2026-12-30", 3), "2027-01-02");
});

test("y range: a small move is not blown up; there is room above for labels", () => {
  const r = yRange([3010, 2998])!;          // −0,4%
  assert.ok(r.min <= 3004 * 0.96 && r.max >= 3004 * 1.04);
  const wide = yRange([100, 120])!;
  assert.ok(wide.min <= 100 && wide.max >= 120 + 20 * 0.35);
  assert.equal(yRange([]), null);
});

test("dots closer than the gap share one label", () => {
  const groups = clusterByGap([{ px: 0 }, { px: 30 }, { px: 100 }]);
  assert.deepEqual(groups.map((g) => g.length), [2, 1]);
});

test("zoomed y range uses only the visible part of the line (+ the point it enters from)", () => {
  const pts = [{ x: 0, y: 3000 }, { x: 10, y: 2000 }, { x: 20, y: 2010 }, { x: 30, y: 2020 }];
  const r = visibleYRange(pts, 15, 30)!;                 // sees 2000 (entry), 2010, 2020 — not 3000
  assert.ok(r.max < 3000 && r.min <= 2000 * 0.97);
  assert.equal(visibleYRange([], 0, 1), null);
});

test("aheadDays: up to the group's recheck day (+1), else the period length, capped", () => {
  assert.equal(aheadDays("2026-12-06", "2026-12-13", "2026-12-17", 10), 5);      // 14..17 + 1 spare day
  assert.equal(aheadDays("2026-12-10", "2026-12-13", null, 10), 3);              // 3-day view, no recheck day
  assert.equal(aheadDays("2026-01-01", "2026-12-13", undefined, 10), 10);        // long view: capped
  assert.equal(aheadDays("2026-12-06", "2026-12-13", "2027-01-30", 10), 10);     // far recheck day: capped
  assert.equal(aheadDays("2026-12-06", "2026-12-13", "2026-12-13", 10), 7);      // recheck not after end: period length
});

test("staleTail: flat stretch from the last world point to the period end (weekend), none when up to date", () => {
  const pts: Point[] = [["2026-12-10", 2800], ["2026-12-11", 2757]];
  assert.deepEqual(staleTail(pts, "2026-12-06", "2026-12-13"), { from: "2026-12-11", to: "2026-12-13", y: 2757 });
  assert.equal(staleTail(pts, "2026-12-06", "2026-12-11"), null);
  assert.deepEqual(staleTail(pts, "2026-12-12", "2026-12-13"), { from: "2026-12-12", to: "2026-12-13", y: 2757 });   // no point inside the period
  assert.equal(staleTail([], "2026-12-06", "2026-12-13"), null);
  assert.equal(staleTail([["2026-12-14", 1]], "2026-12-06", "2026-12-13"), null);   // only later points: nothing to carry
});
