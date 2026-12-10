# Phase 01 — Project setup + world price collectors

**Priority:** high · **Status:** done 2026-12-10 (33 tests, live run 0 failures) · **Effort:** ~3h

## Result (2026-12-10)
- Built as planned; code review report: `reports/code-reviewer-261210-1551-phase-1-collector-review.md`. All HIGH/MEDIUM findings fixed except #8 (SHFE roll in multi-day changes) → moved to phase 02.
- Deviations from this spec:
  - No `currency` / `status` columns in `world_prices.csv`: currency is in `unit`; status lives in `data/fetch_log.csv` (OK, PARTIAL, FAILED, NO_TRADING, SKIPPED).
  - SUSPECT is **computed on read** in phase 02 (raw data stays as fetched).
  - SHFE: up to 5 weekday requests per run (missing or incomplete days in a 5-day window), not 1.
  - Extra guards: Westmetall header check, SHFE `report_date`/`o_code` check, refuse to rewrite >3 values older than 7 days, no retry on 4xx, Vietcombank 0 retries + 5-minute gap, FX older than 7 days = missing, SHFE "today" in Asia/Shanghai time.

## Context
- Plan: [plan.md](plan.md) · verified sources listed there.
- Python package names use snake_case (Python convention).

## Requirements
- Fetch each source independently; one failing source never blocks the others.
- Every stored value carries `series_key, as_of_date, value, unit, currency, source, source_url, contract (SHFE), status, fetched_at`.
- Never invent a value. Failure → row in `data/fetch_log.csv` with `status=FAILED`, no price row. Exchange holiday → `NO_TRADING`.
- Polite: 1 request per source per run, clear User-Agent (`scrapcast/0.1 (personal research)`), 20s timeout, 2 retries.

## Layout
```
scrapcast/
  requirements.txt            # requests, pandas, pytest
  scrapcast/
    config.py                 # series list, item→driver map, thresholds
    sources/
      westmetall_lme.py       # LME Cu/Al/Pb: cash, 3M, stock
      shfe_daily.py           # cu, al, rb, hc main contract by open interest
      vietcombank_fx.py       # USD, CNY sell
      fred_brent.py           # DCOILBRENTEU
      yahoo_comex.py          # HG=F, ALI=F (cross-check only)
    world_price_store.py      # append + dedupe on (series_key, as_of_date)
    vnd_conversion.py         # USD/t, CNY/t, USD/bbl → VND/kg or VND/litre
    cli.py                    # collect | backfill | report | alert
  tests/fixtures/             # saved real responses (html/json/xml/csv)
  data/                       # world_prices.csv, fetch_log.csv
```
Each source module = `fetch(date|None) -> raw` + pure `parse(raw) -> list[Observation]`; tests only hit `parse`.

## Key rules
- **SHFE contract roll:** keep main contract (max open interest) and its `contract`. Daily change is computed **within the same contract** (use that contract's previous settlement), so 2701 → 2702 does not look like a price drop.
- **Conversion:** USD/t × VCB USD sell / 1000 → VND/kg; CNY/t × VCB CNY sell / 1000; Brent USD/bbl × USD sell / 159 → VND/litre. Use the FX of the same `as_of_date` (forward-fill FX on bank holidays).
- **Sanity flag:** one-day move > 4× its 60-day std **and** cross-check source disagrees → `status=SUSPECT` (kept, but excluded from signals).

## Steps
1. Create folder skeleton, `requirements.txt`, `.gitignore` (`.venv`, `__pycache__`, `.env`).
2. Save today's real responses as fixtures (one per source).
3. Write each source parser + test against its fixture.
4. Write store (dedupe, sorted output) + conversion + tests.
5. `cli.py collect` runs all sources, writes CSVs, prints a one-line summary per source.

## Todo
- [x] skeleton + requirements
- [x] fixtures saved
- [x] 5 source parsers + tests
- [x] store + conversion + tests
- [x] `collect` command works locally
- [x] code review findings fixed (+17 tests)

## Success criteria
- `pytest` green; `python -m scrapcast.cli collect` writes rows for every reachable source and a FAILED log row for any unreachable one.

## Risks
- Site layout change breaks a parser → fetch_log shows FAILED; fixture test shows what changed.
- Westmetall shows only the current year → phase 4 must run before 31/12/2026.
- Terms of use of each site not reviewed (personal use, low volume).
