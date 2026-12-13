# Phase 10 — Store Yahoo Brent (BZ=F) every day, data only (O8)

**Priority:** low–medium · **Status:** code done 2026-12-11 (109 tests); user runs `backfill` + pushes · **Effort:** ~1h · **Depends on:** phase 01

## Why (checked 2026-12-11, read-only)
- FRED `DCOILBRENTEU` = EIA `RBRTE` exactly (07/12 95.19, 08/12 101.36 on the EIA page and on FRED). FRED has **not**
  revised 08/12 since we stored it 12-10 → the +6.5% day is real EIA data, not a FRED error.
- FRED (spot) vs Yahoo `BZ=F` (futures), 68 day-to-day moves 01/09 → 08/12: same direction **56/68**, correlation **0.71**,
  daily sd FRED **4.64%** vs Yahoo **2.81%**, **13 days** where the two differ by > 3 points (e.g. 02/10: FRED +18.0%, Yahoo −0.1%).
  → FRED jumps much more than futures, often. Hypothesis (not verified): spot (physical cargo) vs futures.
- EIA page: "Release Date 12/9/2026 · Next Release Date 12/16/2026" → data looks **weekly**, not "1–2 days late".
  So Nhớt will often show "?" for several days each week.
- We don't know yet which one (spot, futures, or neither) the yard's oil price follows. The roadmap's Phase 1 says
  **don't change prediction rules** while we collect data → only **store** BZ=F now, test it in roadmap Phase 2–3.

## Design (data only)
1. `collector/scrapcast/sources/yahoo_comex.py`: add `"BZ=F": ("BRENT_YAHOO", "USD/bbl")` to `SYMBOLS`.
   The collector already loops over `SYMBOLS` (`collector.py:148`) → fetched daily, logged as `yahoo:BZ=F`,
   independent of other sources (a Yahoo failure can't break the run). Update the module docstring (not only COMEX now).
2. `config.SERIES_LABELS`: `"BRENT_YAHOO": "Dầu Brent (Yahoo)"` (for later use; not shown on the page yet).
3. `web/src/lib/format.ts` `SOURCE_NAMES`: `"yahoo:BZ=F": "Dầu Brent (Yahoo)"` → the source chip has a readable name.
4. **Not changed:** `ITEM_DRIVERS["Nhớt"]` stays `("BRENT_FRED", ())`. Adding BZ=F as a cross-check would make
   `suspect_days` turn some Nhớt signals into "?" → that is a rule change, kept for roadmap Phase 3.
   Because BZ=F is not in `ITEM_DRIVERS`, it does not appear in the charts or the market block (`web_data._world_series`).
5. **History (optional, one time):** Yahoo returns ~1 year with `range=1y`. One request on the user's machine fills
   2026 so a backtest can start right away (see question 1).

## Tests
- Parser: fixture `yahoo_bz.json` (small, real shape) → `BRENT_YAHOO` rows in `USD/bbl`, unfinished session skipped.
- Collector: with `SYMBOLS` patched, `yahoo:BZ=F` is logged and stored like the COMEX symbols.
- `pytest -q` (106 → 109), `npm test`, `npm run lint` (needs `npm ci` on this machine).

## Risks
- Yahoo is unofficial (already used for COMEX); it can change or block. Only a cross-check, never a driver now.
- Level differs ~6–12% from FRED → only **% moves** may ever be compared, never levels.

## Answered (user 2026-12-11)
1. Fill 2026 history once: **yes** → `backfill` now also makes one Yahoo request (`range=1y`, only days ≥ `--from`, only adds rows).
2. BZ=F on the Nhớt chart: **hidden** until roadmap Phase 2–3.

## Done 2026-12-11
- `sources/yahoo_comex.py` `SYMBOLS` + `BZ=F`; `collector.backfill` Yahoo step (`BRENT_YAHOO_SYMBOL`, `BRENT_YAHOO_HISTORY`); `config.SERIES_LABELS`; web `SOURCE_NAMES`.
- Tests: parser (fixture `yahoo_bz.json`), daily collect, backfill (one request, nothing before `--from`). 109 pass; web 8 pass; lint not run (no `npm ci`).
- Real check into a scratch copy of `world_prices.csv`: 236 rows 2026-01-02 → 2026-12-09, re-run `added=0 changed=0`.
