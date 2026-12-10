# Phase 07 review — signal log + 3/5/7/10-day scoring (scoring honesty)

Scope: scrapcast/signal_log.py, scrapcast/web_data.py, scrapcast/cli.py (signals/site), .github/workflows/daily.yml,
web/src/components/signal-scores.tsx, market-today.tsx, web/src/app/item/[slug]/page.tsx.
Baseline: pytest 97 pass. Probes (no repo edits, tmp data only):
`/private/tmp/claude-501/-Users-vuhoainam-Documents-aviron-rowaviron-storefront/bf9905da-ccdc-4b62-91b9-23903de4f755/scratchpad/p7/probe1.py`, `probe2.py`.

**Status:** DONE_WITH_CONCERNS — 2 high findings make "% correct" look better than reality.

## Findings (ranked)

### 1. HIGH — daily rows of one unchanged situation inflate n; MIN_N=15 passes on 2 yard events
- Where: signal_log.py:73-93 (`score` counts every logged day), signal-scores.tsx:4,25 (MIN_N on raw n). No disclosure on item page (page.tsx:87-90).
- Scenario (probe P1b): yard Nhôm 55 (11-01) → 52 (11-10) → 50 (11-20); world down >2% the whole time, page logs -1 every day (weekends too).
  h=10 → `n=18, signal_hits 18/18 (100%), baseline 0/18`, no "chưa đủ dữ liệu". Only **2** independent yard moves.
  P1: one single cut (11-19→11-27) gives 7/7 at h=7 and h=10.
- Fix: score per yard event, not per day: collapse rows with the same (item, last_yard_day, signal) to the first row
  (or weight 1/k), apply MIN_N to that count, show "n ngày / n lần vựa đổi giá" on the page.

### 2. HIGH — "Tín hiệu ↑↓ đúng" is compared with a baseline over DIFFERENT rows
- Where: signal_log.py:87-92 (`baseline` summed over all n, no baseline for signal rows); signal-scores.tsx:26-28; page.tsx:89
  tells the reader "Chỉ đáng tin khi tín hiệu đúng hơn hẳn mốc 'không đổi'".
- Scenario (probe P6): 4 ↑ rows (yard +2%, +2%, flat, flat), 16 zero rows (12 moved, 4 flat), h=3.
  UI: signal **2/4 (50%)** vs "Mốc không đổi" **6/20 (30%)** → looks like it beats the baseline.
  Baseline on the same 4 rows = **2/4 (50%)** → a tie. Also MIN_N flag is on n (20), so 2/4 shows without "chưa đủ dữ liệu".
- Fix: add `signal_baseline` (+= baseline_correct only when signal != 0) and show it next to signal hits; apply MIN_N to `signals`.

### 3. MEDIUM — base is frozen at log time; backdated or corrected Sheet rows change the answer
- Where: signal_log.py:63-66 (base = stored `yard_price`, window = quotes dated > signal day).
- Scenario A (P2, Sheet filled late): row 12-05 knows only 11-30 @51, signal -1. A cut dated 12-04 @49 is typed in on 12-07,
  12-09 "giá như cũ" @49. h=5 → **✔ -3.92%**, baseline ✘ — credit for a move that happened BEFORE the signal; yard flat after it.
- Scenario B (P4, typo fixed): logged base 5.3 (typo for 53), Sheet corrected later, next quote 52 →
  **+881%**, signal ✘ and baseline ✘ forever (the log is never re-read).
- Fix: at scoring time compare with the current series: if it has a quote in (last_yard_day, signal day) → status
  "base_changed" (excluded, like no_quote); if current price at last_yard_day differs from stored yard_price → use current / flag.

### 4. MEDIUM — a quote dated on the signal day itself is dropped (3/5-day rows become "no_quote")
- Where: signal_log.py:63 (`row["date"] < d`).
- Fact: the data job runs 06:30 VN; every fixture quote arrives 08:01–16:05 VN (tests/fixtures/yard_sheet_20261210.csv),
  so a quote dated D always postdates the 06:30 row D.
- Scenario (P3): Bình Honda row 12-03 (+1, base 21.7), quote 12-03 08:01 = 22.0, next 12-10 = 22.0.
  h=3, h=5 → **no_quote**; h=7, h=10 → ✔ +1.38% (same move). Short horizons lose exactly the fast reactions the plan cares about.
- Fix: include `d == row date` when `last_yard_day < row date` (that quote was not in the snapshot). Interacts with #3 (decide once).

### 5. MEDIUM-LOW — unknown world move is logged as signal 0 and scored
- Where: signal_log.py:39-40 (pct None → signal 0 kept), score() counts it.
- Scenario (P5): collector gap → world_pct "" , yard flat → `n=1, correct=1, baseline=1`. A week-long gap adds ~7 rows to n
  and to "Đúng (mọi ngày)", helping reach MIN_N with rows where the page showed "không rõ".
- Fix: skip rows with world_pct == "" in score() (or count them as their own status).

### 6. MEDIUM-LOW — market "N phiên" counts data points; SHFE chained level drops a missing day's return
- Where: web_data.py:65 (`pts[-1-n]`), site_data.py:33-43 (`_chained_levels` multiplies value/prev, so a missing day's return is lost).
- Scenario (P8): SHFE 12-01 100, 12-02 101 (prev 100), 12-03 missing (104), 12-04 105 (prev 104) → level 101.97,
  move shown **+1.97%**, real **+5.00%**. world_moves.move() would return None for this gap; the market block does not.
  P7: a missing weekday makes "3 phiên" span 4 sessions.
- Real data today: LME/FRED no weekday gaps since Sep; COMEX gaps = US holidays only (fine); SHFE has 3 days, so moves are None for now.
- Fix: in the market block, return None when a SHFE point's prev != previous same-contract value (reuse wm._path check),
  or compute moves with wm.move(). Spec said FX-adjusted; UI honestly says "chưa tính tỷ giá" (spec deviation, disclosed).

### 7. LOW — a queued scheduled run can be cancelled → that day is missing from the log for good
- Where: daily.yml concurrency (group `daily`, cancel-in-progress false) + new `push` trigger.
- Scenario: push run P1 running at 06:30 VN, scheduled run S queued (pending), another push P2 arrives → GitHub cancels the
  pending S. No `signals` row that day; spec says the log cannot be back-filled. Workflow comment ("a push run waits for the
  daily run and vice versa") is not what GitHub does for >1 pending run.
- Fix: put push runs in their own concurrency group (they never write), keep `daily` for schedule/dispatch only.

### 8. LOW — log row and deployed page come from different Sheet fetches
- Where: cli.py cmd_signals and cmd_site each fetch the Sheet; the build job runs `site` again (3rd fetch).
- Effect: a Sheet edit between steps → log says +1, page shows 0. A same-day manual re-run overwrites the morning row with an
  afternoon snapshot (e.g. after the day's quote arrives, signal becomes 0 and #4's evidence is erased).
- Fix: record signals from the same `data` used for site in the data job, and build the web from the committed site-data.json.

## Checked, no issue
- "today" = VN date (site_data.py:114-115); 23:30 UTC run → VN D 06:30. Commit message uses UTC date (cosmetic only).
- record() idempotent per day, atomic tmp+replace; future-dated Sheet rows rejected (yard_sheet_reader).
- Outcomes recomputed daily, so "no_quote" on day end (quotes not in yet at 06:30) self-corrects later.

## Test gaps that matter
- No test for: overlapping daily rows (#1), signal-row baseline (#2), backdated/corrected base (#3), same-day quote (#4),
  pct None excluded (#5), SHFE gap in market (#6). Each probe above is a ready test case.

## Unresolved questions
- Is the Sheet filled same-day, or in batches days later? Decides how often #3 fires.
- Preferred unit for the headline: per day (current) or per yard event (#1)?
