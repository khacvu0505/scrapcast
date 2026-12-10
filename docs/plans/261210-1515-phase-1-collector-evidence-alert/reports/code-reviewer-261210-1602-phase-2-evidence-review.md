# Phase 02 review: yard sheet reader + evidence report

Date: 2026-12-10. Scope: yard_sheet_reader.py, world_moves.py, evidence_report.py, evidence_markdown.py, config.py, cli.cmd_report and their tests. Tests: 56 passed.
Probes: scratch scripts only. No project files edited, `collect` not run.

## What checks out
- `reports/evidence.md` is exactly what the current code produces (rebuilt in memory, only the timestamp differs).
- Hand checks against data/world_prices.csv all match:
  - Nhôm 11-19→11-27: LME 11-18 2865 → 11-26 2820.5 = -1.55%. First close past -2% is 11-24 (2789, -2.65%), so lag 3.
  - Nhôm 11-30→12-05: COMEX 11-27 2822.25 → 12-04 2929.25 = +3.79%.
  - Bình Honda 11-11→11-26: LME_PB 11-10 1882 → 11-25 1827 = -2.92%. First close past -2% is 11-23, so lag 3.
  - Nhớt 10-30→11-30: Brent 10-29 115.28 → 11-27 99.91 = -13.33%.
- Same-contract SHFE chaining is correct, and so is the same-contract gap check. The no-look-ahead rule ("strictly before") is applied at both ends of the window. The FX formula `(1+p)·F1/F0 − 1` is correct.

## Findings (ranked)

1. **HIGH: COMEX history before 2026-11-01 is dated one day early, so the cross-check can see the future.** `scrapcast/sources/yahoo_comex.py:32` (phase-1 code; the harm shows up in phase 2).
   - **Cause:** the code uses one `gmtoffset` for every bar. That is the offset at fetch time (EST, -5h). Summer bars are stamped 04:00 UTC (midnight EDT). With -5h they land at 23:00 the day before.
   - **Evidence 1:** COMEX_HG and COMEX_ALI have 19 Sunday dates, all on or before 10-25. Friday dates appear only from 11-06 on.
   - **Evidence 2:** in those weeks, COMEX daily returns correlate with LME at 0.05 on the same date, but 0.77 with LME one day later. In normal weeks it is 0.62 on the same date.
   - **Scenario:** a backfilled yard quote on Fri 2026-10-30 uses the COMEX bar dated 10-29. That bar is really the 10-30 session, which settles about 01:00 VN on 10-31. This breaks the no-look-ahead rule.
   - **Current report:** not affected. Every COMEX interval in it starts on or after 11-19.
   - **Fix (code):** compute each bar's date with `datetime.fromtimestamp(ts, ZoneInfo(meta["exchangeTimezoneName"]))`.
   - **Fix (data):** the stored rows need repair. `upsert` never deletes rows, and `protect_before` would block more than 3 rewrites, so the user has to drop and refetch the COMEX rows by hand.

2. **HIGH: a collector outage looks like "world flat" and is counted as a mismatch.** `world_moves.py:104-105` together with the 8-day staleness allowance.
   - **Probe:** LME has data only up to 12-01. Yard Nhôm goes 50 → 47 between 12-03 and 12-08. Result: `move = 0.0` ("no new world data"), `predicted = 0`, `match = False`, `score('match') = (0, 1)`.
   - **Why it is wrong:** up to 8 days of missing data becomes a measured 0%. That 0% then lowers both the match rate and the rule score.
   - **Fix:** return 0.0 only when no trading day can fall in the gap (for example, `to_day − points[base].day ≤ 3`, i.e. a weekend). Otherwise return None ("no new data").

3. **HIGH: an SHFE contract roll plus a missing day silently drops a day's move.** `world_moves.py:89`. The gap check only runs when the contract stays the same.
   - **Probe:** 12-01 is contract 2701 at 21000. 12-02 is missing (say 2701 fell 4.8% that day). 12-03 is the roll to 2702 (19600, prev 19600). Result: `move = 0.0`, with no reason given. The spec says this must be None.
   - **Fix:** on a contract change, still demand that `before` is the previous SHFE trading day. The collector could store the previous trading date, or use a calendar. At minimum, return None when the calendar gap is more than a weekend.

4. **HIGH: a non-ISO 10-character date gets through and corrupts or crashes the report.** `yard_sheet_reader.py:55-58` only checks `len(day) == 10`.
   - **Probe 1:** the dates `30/11/2026`, `05/12/2026` and `2026-11-27` are all accepted with `problems = []`. The series is sorted as text: `[05/12 53, 2026-11-27 52, 30/11 51]`, so the intervals are fake.
   - **Probe 2:** `build()` then crashes with `ValueError: Invalid isoformat string: '30/11/2026'`. So does `2026/11/30`. One bad row kills `report`.
   - **Why it matters:** a Sheet cell typed as a date in the VN locale exports as dd/mm/yyyy.
   - **Fix:** `date.fromisoformat(day[:10])` inside try/except, and send failures to `problems`. Optionally parse dd/mm/yyyy explicitly.

5. **MEDIUM: the suspect-spike filter is a no-op for nearly all history.** `evidence_report.py:101` uses only `crosses[0]`. For metals that is SHFE_*, which has 3 rows starting 12-07. `world_moves.py:76` treats a missing cross value as "confirmed".
   - **Probe:** add a fake +15% LME_AL print on 11-24. Checked against SHFE_AL: suspect set is `{}`. Interval 11-19→11-25 then shows world +11.95% and is scored as a mismatch. COMEX_ALI, which has data that day, would have flagged both 11-24 and 11-25.
   - **Also:** cross moves are never suspect-filtered.
   - **Fix:** use the first cross series that has a value on that day. If no cross has data, mark the day as unknown or suspect instead of passing it.

6. **MEDIUM: for SHFE, the suspect check uses raw returns, so a contract roll becomes a "spike".** `world_moves.py:69-70` compares consecutive points by `value`, not `value/prev`. This applies to Sắt, whose driver is SHFE_RB.
   - **Probe:** a quiet 2701 history, then a roll to 2705 that is 3% higher with no real move. Result: `{'d030'}` is flagged, so every window that contains the roll day becomes None.
   - **Fix:** for SHFE, use `p.value / p.prev` (both for the driver and for `cross_ret`).

7. **MEDIUM: NFD Unicode (decomposed accents) splits one item into two without any warning.** `yard_sheet_reader.py:24-29`.
   - **Probe:** "Nhôm" typed in NFD (Unikey "tổ hợp" mode, or some copy-pastes) prints the same but does not match. You get two series and a second "Nhôm" section saying "Chưa gắn giá thế giới".
   - **Headers:** an NFD header row raises "missing columns", which at least fails loudly.
   - **Fix:** apply `unicodedata.normalize("NFC", …)` in `_canonical` and `_column`.

8. **MEDIUM: currencies get mixed when FX is missing or present.** `world_moves.py:112-119`.
   - **Spec vs code:** the spec says "FX max 7 days old, else None". The code instead scores the USD move. Today every interval is USD, and the table labels it.
   - **Path vs pct:** when FX *is* included, `pct` is in VND but `path`, and so the lag, stays in USD.
   - **Probe:** USD -0.5% and FX +3% give pct +2.49%, so `predicted = +1` and `match = True`. But `lag = None`, because the USD path never crosses 2%.
   - **Fix:** convert every path point with its own FX, or keep pct and path in the same currency. Then decide, and document, whether missing FX means None or "USD, labelled".

9. **MEDIUM (design risk): the source column is dropped, so a change of yard looks like a price change.** `YardPrice` has no source.
   - **Scenario:** yard A quotes Nhôm at 52, the next day only yard B quotes 55. That is a +5.8% "event", far above the 0.5% noise floor.
   - **Real data:** the 12-10 rows have no or different sources (Bình, Xingfa).
   - **Fix:** keep `source` and show it in the event table. Better, build series per (item, source), or flag intervals where the source changed.

10. **LOW: prices have no sanity bounds.** `_price` accepts `"70000"` (raw VND, so 1000× too big), `"inf"` and `"1e3"`.
    - `"22.000"` and `"22,000"` both become 22.0, which happens to be right.
    - `"1.234,5"` is rejected and reported, which is good.
    - **Fix:** reject non-finite values. Add a per-item plausible range, or flag a day-over-day jump over 30% as a problem.

11. **LOW: two date edge cases are reported but not handled.**
    - "Ngày áp dụng" with a time (`2026-12-01 08:00`) is skipped. The spec allows HH:MM, so use `[:10]` here like the fallback does.
    - A BOM before "Ngày giờ tin" hides that column, so rows with an empty Ngày áp dụng are skipped. `fetch()` should decode with `utf-8-sig`.

12. **LOW: the staleness limit is off by one.** `world_moves.py:62` allows a point 8 days old (`> MAX_STALE_DAYS + 1`), but the docstring says at most 7.

## Informational
- **Success criterion not met:** the spec expects aluminium 4/4 matches with lag ~1–10. The report shows Nhôm 1/3 vs LME (2/3 vs COMEX), and rule 0/3.
  - **Likely cause (not a bug):** each event is judged only on the world move since the previous yard quote. When quotes come every 1–5 days and the lag is about 3–7 days, the window is too short.
  - **Next step:** reconcile with the hand analysis before trusting the metric.
- **Different bases:** the rule score counts only intervals where the world move is known, while the baseline counts all intervals. Both show their n, so this is fine, but they are not like-for-like.

## Test gaps that matter
- No test for: a contract roll plus a missing day (#3), an outage turning into 0% (#2), a suspect check where the cross has no data or only COMEX has data (#5), a roll counted as a spike (#6), non-ISO dates (#4), NFD text (#7), FX plus path or lag together (#8), or the exact staleness boundary.
- No test for COMEX dates across DST (#1). There is no fixture with summer timestamps.
- `test_shfe_missing_trading_day_breaks_chain` only covers the same-contract case.

**Status:** DONE_WITH_CONCERNS
