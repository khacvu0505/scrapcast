# Phase 08 — Backfill SHFE 2026 + exchange-rate history

**Priority:** medium · **Status:** code done 2026-12-10 (steps 1–4, 105 tests); step 5 = user runs backfill + pushes · **Effort:** ~2h · **Depends on:** phases 01, 04

## Why
`data/world_prices.csv` on 2026-12-10:

| Series | From | To | Rows |
|---|---|---|---|
| LME_* (Westmetall) | 2026-01-02 | 2026-12-09 | 239 |
| SHFE_AL / CU / RB / HC | 2026-12-07 | 2026-12-09 | **3** |
| USDVND_VCB_SELL, CNYVND_VCB_SELL | 2026-12-10 | 2026-12-10 | **1** |

- **Sắt** uses `SHFE_RB` as its driver, so it has almost no world history. O1 (aluminium vs SHFE) can't be measured.
- With no FX history, every world move stays in USD/CNY. Web and evidence show "(chưa tính tỷ giá)" (`world_moves.py:119`).

## Sources checked 2026-12-10 (one request each)
- **SHFE** `kx20260105.dat` → HTTP 200 (122 KB). Old daily files are available, and the parser already exists (`sources/shfe_daily.py`).
- **Vietcombank website API** `https://www.vietcombank.com.vn/api/exchangerates?date=YYYY-MM-DD` → JSON with `cash`, `transfer`, `sell` for USD and CNY, for any past date (also Sunday 2026-01-04). `robots.txt`: `Allow: /`.
  - Same bank and same **sell** rate as today's XML source, so the history fits the existing series `USDVND_VCB_SELL` / `CNYVND_VCB_SELL`. No Yahoo fallback needed.
  - The API gives the **last rate of the day** (12-10: USD 26180, updated 17:43). The XML stored at 06:30 gave **26160** (an earlier rate the same day). Difference 0.08%.
- Not used: Yahoo `VND=X` / `CNY=X` (unofficial, mid-rate, a different level from VCB sell); FRED `DEXVNUS` → 404 (series does not exist).

## Design
1. **New source** `sources/vietcombank_history.py`: `fetch(day)` → USD + CNY sell for that date. Guard: the response `Date` must equal the requested day, otherwise fail (never store another day's rate under this date, same as SHFE).
2. **New CLI command** `backfill --from 2026-01-02 [--to YYYY-MM-DD]`, one-off:
   - SHFE: every weekday that does not have all 4 SHFE series yet; 404 = no trading; 1 s pause (as today).
   - FX: every calendar day **before today (VN)** that has no VCB row yet; **5 s pause** (≈ 343 days → ~30 min).
   - Writes with the existing `store.upsert` (only adds rows, so the old-data protection is not triggered) and logs each request in `fetch_log.csv`.
   - Can be stopped and run again: already-stored days are skipped.
3. **Daily collect (FX):** replace the XML (intraday rate) with the new API for **closed days only**: the last 5 days before today (VN) that are missing. Each stored day is then the final rate and never changes. The 06:30 run uses yesterday's final rate (≤ 7 days old, already accepted by `MAX_FX_AGE_DAYS`).
   - One-time effect: the row 2026-12-10 (XML 26160) is replaced by the final rate 26180 → 1 "changed" row.
   - The old XML source and its 5-minute rule are removed.
4. **Nothing changes** in `world_moves`, `site_data`, `web_data` or the web: they already read `USDVND_VCB_SELL` / `CNYVND_VCB_SELL`. Once history exists, `fx_included` becomes true by itself.

## Steps (one at a time, tests after each)
1. `vietcombank_history.py` + parser tests with a saved JSON fixture (incl. wrong-date guard, missing CNY).
2. `collector.py`: FX lookback over closed days (replaces XML) + tests.
3. `backfill` in `collector.py` / `cli.py` + tests (skips stored days, pauses, 404 handling) — network mocked.
4. Run pytest + lint, code review, fix.
5. **User** runs the backfill locally (Claude prepares the commands):
   ```sh
   cd ~/Documents/Mine/scrapcast && git pull            # get the bot's latest data commit first
   cd collector && ../.venv/bin/python -m scrapcast.cli backfill --from 2026-01-02
   ../.venv/bin/python -m scrapcast.cli report && ../.venv/bin/python -m scrapcast.cli site
   ```
   then commit + push code and `data/` together (not between 06:00–07:00 VN, to avoid a merge conflict with the bot).
6. Update HANDOFF + plan.md.

## Success criteria
- SHFE_* has a row for every SHFE trading day from 2026-01-05.
- USDVND/CNYVND_VCB_SELL have a row for every day from 2026-01-02 to yesterday.
- `data/evidence.md` and the web no longer show "(chưa tính tỷ giá)" for moves inside 2026.
- 96 old tests still pass, plus the new ones.

## Risks
- The VCB API is not documented and could change or block us → daily collect logs FAILED (as now). FX is ≤ 7 days old, so a short outage changes nothing.
- The API's request limit is unknown → 5 s pause, one-off run, stop at the first 4xx.
- SHFE holidays (Chinese New Year, October) → 404 = NO_TRADING, normal.
- History mixes "final rate" days with the single XML day → fixed by step 3 (that row is replaced).

## Decisions (user, 2026-12-10)
1. Daily collect switches to the API, **closed days only** (final rate of each day); the XML source is removed.
2. Backfill starts on **2026-01-02** (same as LME).
3. Backfill runs **locally** on the user's Mac; user commits + pushes code and `data/` together.
