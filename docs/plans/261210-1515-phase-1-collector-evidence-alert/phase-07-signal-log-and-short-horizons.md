# Phase 07 — Daily signal log, short horizons (3 / 5 / 7 / 10 days), "Thị trường hôm nay"

**Priority:** high (a track record cannot be rebuilt later) · **Status:** approved 2026-12-10 (10-day limit confirmed); starts after the phase-06 review fixes · **Effort:** ~3h · **Depends on:** phase 06

## Context
- User 2026-12-10 17:4x, after the requirement gap review: drop 7d/15d/30d; keep only horizons that are
  feasible, **max 10 days** → **3, 5, 7, 10 days**.
- Evidence behind it (small n, see plan.md O5): yards followed world rises in ~1–2 days and falls in ~8–13 days;
  beyond ~10 days the forecast would mostly be a guess of the world price itself.
- Requirements still missing (gap review): % moves over N days, real "% dự báo đúng" per horizon, market block.

## What gets built
1. **Signal log** `data/signals.csv`, one row per item per day (written by the daily run):
   `date, item, driver, world_pct_since_last_yard, signal (-1/0/+1), yard_price_at_signal, last_yard_day`.
   Append-only; re-runs on the same day replace that day's row (idempotent).
2. **Scoring per horizon h ∈ {3, 5, 7, 10}:** for each logged signal older than h days, compare with the yard price
   on day+h (latest quote on/before that day):
   - outcome = yard moved ≥ noise floor (0.5%) the same way → ✔, opposite → ✘, no move → "không đổi";
   - also score the "no change" baseline on the same rows;
   - **no new yard quote between day and day+h → "chưa có giá vựa mới"**, excluded from the % (not counted as
     "no change": we cannot tell unchanged from unreported).
   - Report % correct per item × horizon with n; n < 15 → "chưa đủ dữ liệu".
3. **"Thị trường hôm nay" block** on the overview: each world series' latest value and % move over 3 / 5 / 7 / 10
   trading days (SHFE chained across rolls; FX-adjusted when FX history exists).
4. Item page: table "Tín hiệu đã ghi & kết quả" (last 30 signals with 3/5/7/10-day outcome).
5. Small UI fix: chart range buttons to ≥ 44 px.

## Not in this phase (decided in the gap review)
- Removed: OpenAI/LLM, news RSS, login/auth, Prisma/DB, cron route + CRON_SECRET, Zustand, "Chạy dự báo ngay",
  reference-price form (Sheet instead), 7d/15d/30d selector, confidencePct until it can be measured.
- The chart RANGE picker (1 tháng … tất cả) stays: it is for viewing history, not a forecast horizon.

## Risks
- Yards post every few days → many 3-day rows will be "chưa có giá vựa mới". Logging "giá như cũ" days in the
  Sheet makes short horizons measurable.
- Signal log starts today; history before today is not back-filled (a re-computed past would not be what the page
  actually showed).

## Todo
- [ ] signals.csv writer (idempotent) + tests
- [ ] horizon scoring + baseline + "no new quote" handling + tests
- [ ] site-data.json: market block + signal history (schema_version 2) + tests
- [ ] web: market block, signal table, 44 px buttons; npm test/lint/build
- [ ] workflow commits data/signals.csv
