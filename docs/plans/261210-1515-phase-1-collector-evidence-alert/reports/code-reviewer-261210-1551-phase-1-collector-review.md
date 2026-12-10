# Code review: phase 1 collector (scrapcast)

Date: 2026-12-10 15:51 (Asia/Saigon). Reviewer: code-reviewer. Read-only review: no project files edited, no live `collect` run.

## Scope
- Files: `scrapcast/{models,http_client,world_price_store,vnd_conversion,config,collector,cli}.py`, `scrapcast/sources/*.py`, `tests/*.py`, about 750 LOC
- Spec: `phase-01-project-setup-and-world-price-collectors.md`
- Tests: `.venv/bin/python -m pytest -q`: **16 passed**
- Probes: scratch script `/private/tmp/claude-501/-Users-vuhoainam-Documents-aviron-rowaviron-storefront/bf9905da-ccdc-4b62-91b9-23903de4f755/scratchpad/probe.py`, run with mocked sources and temp CSVs. Labels P1 to P9 below refer to its output.

**Status:** DONE_WITH_CONCERNS

## Findings (ranked)

### 1. HIGH: any 404 from any source is logged as NO_TRADING, not FAILED
- **Where:** `scrapcast/collector.py:27-28`. `_run` catches `http_client.NotFound` for every job, not only for SHFE.
- **What goes wrong:** Westmetall moves its URL, or FRED/Yahoo drop a symbol, and the server answers 404. The source is logged `NO_TRADING`, and `cli.py:19` counts only `FAILED`, so the run prints "0 failed". (Probe P1: westmetall 404 gives `NO_TRADING HTTP 404`.)
- **Why it is HIGH:** Westmetall only shows the current year. A silent gap there cannot be fetched again after 31/12.
- **Fix:** map 404 to NO_TRADING only inside the SHFE job (for example a `no_trading_on_404=True` flag, or catch it in a SHFE wrapper). Every other source treats 404 as FAILED. Add a test.

### 2. HIGH: a SHFE 404 on a weekday is cached forever as a "known holiday"
- **Where:** `scrapcast/collector.py:39-49`. Every `shfe:<day>` row with status NO_TRADING goes into `closed`, and that day is never asked for again.
- **What goes wrong:**
  - **Transient 404:** a CDN hiccup or a file published late. The trading day is skipped forever, and its status is NO_TRADING, never FAILED. (Probe P2: 12-09 returns 404 once, and runs on 12-11 and 12-12 never retry it.)
  - **URL change at SHFE:** every weekday from then on becomes "NO_TRADING". The fetch log looks healthy, and the plan's "no silent gaps" goal fails.
- **Fix:**
  - Trust a NO_TRADING day only when a later SHFE trading day is already in `have`. A later file exists, so the 404 day was really a holiday.
  - If every weekday in the lookback window returns 404, log FAILED.
  - Optionally, keep a short CN holiday list.
- **Test gap:** `tests/fixtures/shfe_kx20261206_sunday_404.html` is saved but no test uses it.

### 3. MEDIUM: `date.today()` on a UTC runner makes SHFE one day late, and the result depends on run timing
- **Where:** `scrapcast/collector.py:55`, with the lookback starting at `back=1` in `collector.py:45`.
- **What goes wrong:**
  - The cron `30 23 * * *` runs at 2026-12-10 23:30 UTC, which is 12-11 06:30 in Vietnam.
  - `date.today()` returns **12-10**, so the lookback is 12-05..12-09. The 12-10 SHFE session closed at 15:00 China time, but it is not fetched until the next day. (Probe P3: the UTC date gives [12-07, 12-08, 12-09], the VN date adds 12-10.)
  - So the 06:30 alert compares LME D-1 with SHFE D-2. `SHFE_RB` is the main price driver for "Sắt".
  - GitHub scheduled runs often start 10–60+ minutes late. A late run crosses 00:00 UTC, so the same job sometimes sees D and sometimes D-1.
  - Local runs on this Mac use Vietnam time, so CI and local results differ.
- **Values are not wrong:** the other sources take their dates from the data itself (Westmetall row, VCB `<DateTime>`, FRED, Yahoo exchange offset). Only the SHFE day list depends on `today`.
- **Fix:** `today = today or datetime.now(ZoneInfo("Asia/Shanghai")).date()`. Shanghai and Saigon give the same date at 06:30 VN. Add a test that patches the clock to 23:30 UTC.

### 4. MEDIUM: http_client retries 4xx (429/403) and breaks Vietcombank's 1-request-per-5-minutes rule
- **Where:** `scrapcast/http_client.py:30-37`. `raise_for_status()` raises `HTTPError`, which is a `RequestException`, so 4xx is retried. (Probe P4: a 429 leads to **3 requests** within about 6 s.)
- **Evidence the rule is already broken:** `data/fetch_log.csv` shows Vietcombank fetched at 08:46:13 and again at 08:47:10, 57 s apart. Nothing stops a manual re-run or a `workflow_dispatch` right after the cron run.
- **Fix:**
  - Retry only network errors and 5xx. Never retry 4xx.
  - For VCB: use `RETRIES=0`, and skip the source (status `SKIPPED_RATE_LIMIT`) when `fetch_log` has a `vietcombank` row less than 5 minutes old.

### 5. MEDIUM: a Westmetall column change silently rewrites the whole year
- **Where:**
  - `scrapcast/sources/westmetall_lme.py:48`: the cash, 3M and stock values are read by column position, and the header `<th>` names are never checked.
  - `scrapcast/world_price_store.py:43-47`: every run upserts all ~239 dates, and a changed value just replaces the old one.
- **What goes wrong:** Westmetall swaps or adds a column. Every 2026 row is overwritten with wrong values and the status is still `OK`. (Probe P7: swapping cash and 3M gives `changed=474`.) The full year cannot be fetched again after 31/12.
- **Fix:**
  - Check that the header row has `Cash-Settlement`, `3-month`, `stock` in that order, and raise if not.
  - In `upsert`/`_run`, refuse to rewrite more than a few past dates in one run (for example >5 changes older than 7 days): log `SUSPECT` and do not write.
  - The same guard also protects the 238 FRED rows that are re-upserted every day.

### 6. MEDIUM: a partial SHFE file counts as OK and is never retried
- **Where:**
  - `scrapcast/sources/shfe_daily.py:39-40`: a missing product is just skipped.
  - `scrapcast/collector.py:31-38`: the run is OK if it has at least 1 row, and `have` counts the day as done if any `SHFE_*` key exists.
- **What goes wrong:** the file has no `hc_f` rows, or its settlement prices are blank. The job is `OK rows=3`, and SHFE_HC for that day is lost forever. (Probe P6: rows=3, and the day is not in the refetch list.)
- **Fix:** if `len(out) < len(PRODUCTS)`, log `PARTIAL`/FAILED with the missing keys. `have` should require all 4 series before a day counts as done.

### 7. MEDIUM: the SHFE parser does not check that the file is for the requested day
- **Where:** `scrapcast/sources/shfe_daily.py:28-44`. `as_of_date` is set from the requested `day`. The file's own `report_date` (`20261209` in the fixture) and `o_code` (`0000` means success) are ignored.
- **What goes wrong:** this is a **hypothesis, not observed**. If SHFE ever serves the latest file, or a cached or redirected file for another date, its prices are stored under the wrong date. (Probe P5: the 12-09 file parsed as 12-10 is stored as 2026-12-10 without any error.)
- **Fix:** raise if `data["report_date"] != day.strftime("%Y%m%d")` or `data.get("o_code") != "0000"`. This is a cheap guard.

### 8. MEDIUM: the gap between SHFE contracts at a roll is as big as the 2% alert threshold
- **Where:** `scrapcast/sources/shfe_daily.py:41`. The `value` series holds whichever contract has the most open interest each day.
- **Evidence:** on 12-09, the price gap between the two contracts with the most open interest was AL 2702 vs 2701 **−2.27%**, CU 2701 vs 2702 **+2.01%**, RB 2705 vs 2701 −1.31%.
  - CU will roll 2701 → 2702 in the next weeks. That creates a ~2% step in `SHFE_CU.value` with no real market move.
  - Phase 3 alerts on a ≥2% move "since the item's last yard price", which is often weeks earlier. A plain value-to-value comparison across a roll can raise a false alert.
  - The phase-1 "4× std" sanity flag will also trigger on roll days.
- **What `prev_value` covers:** it only fixes 1-day changes. Multi-day moves need chaining `value/prev_value` every day, and one missing day breaks the chain.
- **Fix:** either store a roll-adjusted continuous index (product of daily `value/prev_value` ratios), or write the contract down and enforce it for phase 2/3. Add a roll-day fixture or test, for example the AL roll on 12-03 that the plan mentions.

### 9. MEDIUM: an exception outside the per-source try stops the run with no log written
- **Where:**
  - `scrapcast/collector.py:33`: `store.upsert` is outside the `try`.
  - `collector.py:66`: `_shfe_days_to_fetch` reads both CSVs outside any `try`.
  - `collector.py:70`: `append_log` runs only at the very end.
- **What goes wrong:** a disk or permission error, or a corrupted `fetch_log.csv` (bad header gives a `KeyError` on `r["source"]`), makes `collect()` raise. Prices already written stay, and **no fetch_log row** is written. The remaining sources are skipped, which breaks "never blocks the others". (Probe P9: OSError, and the log file does not exist.)
- **Fix:** move `upsert` inside the `try` (or a second `try`), wrap the SHFE planning in its own `try`, and call `append_log` in a `finally`.

### 10. LOW: duplicate keys in one batch are silently "last wins"
- **Where:** `scrapcast/world_price_store.py:37-47`.
- **What goes wrong:** two observations with the same (series, date) in one batch give `(added=1, changed=1)`, and the second value wins. (Probe P8.) A Yahoo bar whose timestamp is not midnight could produce this (**not verified**).
- **Fix:** raise or log when a batch has the same key twice with different values.

### 11. LOW: FX forward-fill has no age limit
- **Where:** `scrapcast/vnd_conversion.py:15-19`.
- **What goes wrong:** VCB fails for 3 weeks, and conversions silently keep using a 3-week-old rate. That is a guess, which the "never a guess" rule forbids.
- **Fix:** add `max_age_days` (for example 5) and return None when the rate is older.

### 12. LOW: the spec is not fully met
- **Where:** `scrapcast/models.py:12-15`.
- The spec asks for `currency` and `status` on every row, plus the `SUSPECT` sanity flag. None of these are implemented.
- Adding the columns later works, because `_write` fills empty values. Decide now whether the SUSPECT check belongs in phase 1.

### 13. LOW: `upsert` ignores changes to `prev_value` and `unit`
- **Where:** `scrapcast/world_price_store.py:43`.
- A correction to `prev_value` (the input for SHFE roll handling) is never stored.

### 14. LOW: `--date` only changes the SHFE day list
- **Where:** `scrapcast/cli.py:29`.
- All other sources still fetch live data. The help text should say so.

## Test gaps that matter
- No test for a 404 from a source other than SHFE (#1), for a transient SHFE 404 (#2), or for the default `today` timezone (#3).
- No `http_client` tests: retry on 5xx, no retry on 4xx, NotFound (#4).
- No Westmetall test for header order or for `-` / empty cells (#5).
- No SHFE tests for a partial file, `report_date` mismatch, subtotal rows, or a roll day (#6, #7, #8). The unused 404 fixture belongs here.
- No VCB tests for an `AM` stamp, a missing `<DateTime>`, or `Sell="-"` on USD/CNY.
- The Yahoo test covers only one moment ("session still open"). There is no fixture for "session closed" or a weekend.

## Notes
- **Data/log mismatch:** `data/fetch_log.csv` says the first run added 4 rows each for `yahoo:HG=F` and `ALI=F`, but `data/world_prices.csv` has 3 rows per COMEX series. The upsert code never deletes rows, so the still-open 12-10 bar was most likely removed by hand after the skip fix. Check whether this local CSV is the one that will be committed.
- `.DS_Store` sits in the project root and is not in `.gitignore`.
- **Writes:** the write to `world_prices.csv` is atomic on POSIX (tmp file + replace). There is no fsync, which is fine for this use.

## Positive observations
- Every source takes its date from the data itself (Westmetall row, VCB stamp, FRED, Yahoo exchange offset), never from the clock.
- `prev_value` is kept for the same contract. Subtotal rows (`小计`) and blank settlement prices are filtered out.
- An identical re-fetch does nothing, and the file stays sorted.
- A source that returns 0 rows is logged FAILED.
- The parsers are pure, and the tests run on real saved responses.

## Unresolved questions
1. What does VCB `<DateTime>` mean: the time of the last rate update, or the current server time? At 06:30 VN this decides whether the stored rate is dated D-1 (yesterday's last rate) or D (yesterday's rate labelled today). Not verified.
2. Yahoo at 18:30 ET (the cron time): does `currentTradingPeriod.regular` already point to the next date, and does the D-1 bar include Globex evening trades? Not verified. The 5-day window plus upsert should fix a partial bar within a few days.
3. Can GitHub's US runners reach SHFE and VCB (geo-blocks, 20 s timeout)? Not verified. Test this with one manual `workflow_dispatch`.
4. Phase 4: add a workflow `concurrency:` group, so the cron run and a manual run cannot both commit the CSVs.
