# Phase 20 — World prices for 2025 + a "12 tháng" look-back

**Priority:** low–medium (more context on the chart) · **Status:** **done 14/12 — waiting for user push** (approved: all proposals) · **Effort:** ~2–3h · **Depends on:** —

User 14/12: "chỗ này có thể xem thêm năm trước được không" (group chart, "KHOẢNG THỜI GIAN"). Then: "lấy thêm dữ liệu thế giới 2025
cũng được, chứ giá vựa 2025 không có". So last year = **world line only, no yard dots, no "cùng chiều" bands**.

## What is true today (checked 14/12)
- `data/world_prices.csv` starts **2026-01-02** (LME, FX, Brent) / 2026-01-05 (SHFE); COMEX from 2026-06-10.
- Westmetall **has older years**: the page links `&year=2008…`; `&year=2025` for `LME_Al_cash` returned **253 days, same 4 columns**.
  The comment in `sources/westmetall_lme.py:3` ("CURRENT YEAR only") is out of date.
- `collector.backfill` (`collector.py:161`) covers SHFE (per day), Vietcombank final rates (per day), Yahoo BZ=F (~1 year) —
  **not** Westmetall, FRED or COMEX. SHFE / Vietcombank / FRED for 2025: **not tested yet**.
- Periods are fixed in `group_data.PERIODS` (`group_data.py:19`) + `PERIOD_KEYS` (`web/src/lib/group-view.ts:6`); longest = "Từ đầu năm".
- `web_data._world_series` keeps `HISTORY_DAYS = 400` days (`web_data.py:22`).
- **Trap:** `strong_line` (the "rất mạnh" line, `group_data.py:57`) and `sessions_needed` / `recheck` ("Nên xem lại",
  `group_data.py:156`) use **every point in that series**. More history → these numbers change (Nhôm "rất mạnh" 8,1% etc.),
  even though no rule changed.

## Changes
1. **Backfill 2025 (one-off, run locally, only ADDS rows)**
   - `westmetall_lme.fetch(metal, year=None)`: optional `year` → `&year=YYYY`; fix the comment. Daily run unchanged (no year).
   - `collector.backfill`: add Westmetall for each year from `first.year` to last year (CU, AL, PB); FRED from `first`.
     SHFE + Vietcombank already go back by day (~250 + ~365 requests, with the existing pause).
   - `cli.py backfill --from 2025-01-01`. Store protection unchanged (adds only).
   - Before the real run: fetch **one day** of SHFE and Vietcombank for 2025 to see they answer (read-only).
2. **"12 tháng" period**
   - Python `PERIODS` + `("365", "12 tháng", 365)`; web `PERIOD_KEYS` + `"365"`. Old data without it → button hidden (already handled).
   - `HISTORY_DAYS` 400 → ~750 so "So với kỳ trước" for 12 tháng has 2025 data (previous 12 months only partly covered → must show
     "chưa đủ dữ liệu", never a guessed %; check `_stats` does this).
3. **Keep forecast numbers the same (proposed, see question 2):** `strong_line` and `sessions_needed` only use points
   from `config.STATS_FROM = "2026-01-01"`. Then "rất mạnh", "Nên xem lại", Telegram stay exactly as now
   (Giai đoạn 1 rule: do not change how predictions are measured). Revisit in 02/2027.
4. `site-data.json` grows by ~10 series × ~250 points (estimate ~50 KB, now 194 KB) — check after build.

## Tests
- Python: westmetall URL with/without year; parse a saved 2025 fixture; backfill calls Westmetall per year and skips stored days;
  `PERIODS` has "365"; `_stats` with half-missing previous period → no number; `strong_line` / `sessions_needed` ignore points before `STATS_FROM`
  (same output as today's data).
- Web: period list includes "12 tháng" when present; chart shows world line before the first yard price with no dots/bands.
- Full checks: `pytest -q`, `npm test && npm run lint`, build, screenshot.

## Open questions (user)
1. Button: **"12 tháng"** (always 1 year back from today — proposed) or **"Năm 2025"** (fixed calendar year)?
2. More history changes "rất mạnh" and "Nên xem lại": **keep today's numbers** (step 3, proposed) or let them use 2025 too?
3. COMEX (only a cross-check, Yahoo ~1 year): backfill too, or skip? (proposed: skip)

## Hand-over
- `data/world_prices.csv` gets ~2000+ new rows from the local backfill → user commits it together with the code.
- Push → Run workflow so the web gets the new periods.

## Progress 14/12
- User: "ok, làm theo đề xuất" → 12 tháng (rolling), keep forecast numbers (STATS_FROM), skip COMEX.
- `westmetall_lme.url_for/fetch(metal, year=None)` + fixture `westmetall_lme_al_2025.html` (253 days, values read by hand).
- `collector.backfill`: Westmetall per PAST year (current year = daily run), FRED from `--from` when earlier than `FRED_SINCE`.
- `config.STATS_FROM = "2026-01-01"` → `group_data._stats_points` used by `strong_line` and `sessions_needed`.
- `PERIODS` + `("365", "12 tháng", 365)`, web `PERIOD_KEYS` + `"365"`. **`HISTORY_DAYS` stays 400**: "So với kỳ trước" uses every stored
  row (`wm.load_points(rows, …)`), not the chart series, and 400 days already cover a 365-day chart.
  Previous 12 months only partly covered → measured from the first stored day and labelled "từ dd/mm" (existing `_world_change` rule).
- Web: `format.dmFor` — dates in another year show dd/mm/yyyy (period line, "So với kỳ trước", chart x axis).
- Live check before the run: SHFE 12/03/2025 (4 series), Vietcombank 12/03/2025 (USD, CNY), FRED from 2025-01-02 — all answer.
- Backfill run (Mac): 651 requests, 614 days stored, 0 failed (37 SHFE holidays = NO_TRADING); `world_prices.csv` +4246 rows, 0 changed.
- Forecast numbers (outlook, strong, recheck per group) compared before/after the backfill: **identical**.
- Visible change: "Từ đầu năm" now measured from the 31/12/2025 session (was from 02/01 with "chỉ có từ 02/01"): Nhôm −8,9% → −8,2%.
- Checks: Python 198, web 23, lint, build ✓; screenshots desktop + phone with site-data built in the scratchpad.
