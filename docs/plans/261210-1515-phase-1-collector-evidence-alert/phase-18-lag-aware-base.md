# Phase 18 — Measure the world move from the yard's last price CHANGE (max 14 days back), not from the last quote

**Priority:** high (the outlook can say "Đứng yên" while the world already moved ≥ 2%) · **Status:** **done, pushed `c54d9cc` 13/12, live after Run workflow `49061808440`**
(user approved the plan + proposed answers: 14 days; per-group cap later; show the date range with "độ trễ đo từ n lần")
· **Effort:** ~2–3h · **Depends on:** 13, 16 · User 13/12: "làm theo đề xuất (B), đợi có thêm nhiều data thì có thể fix lại sau".

## Problem (evidence)
- `site_data._since_last_price` (`collector/scrapcast/site_data.py:64-72`) measures the world from `ev.prices[-1][0]` = the
  **last quote**, even when the yard re-quoted the SAME price. `history.mornings` (`history.py:41-66`) does the same for past calls.
- Nhôm 13/12: the yard last CHANGED price 05/12 (51 → 53); world −1,4% (05→11/12) then −1,7% (11→12/12) ≈ **−3,1%**
  (`data/evidence.md:18-24`). The repeat quotes 53 on 11/12 and 12/12 reset the count → page shows 0%, "Đứng yên".
- Nhôm yard lag is 10–13 days (2 samples, `evidence.md:14`): a repeat quote 6–7 days after a world move is most likely
  "not yet", not "decided to ignore it". `evidence.md` scores the 14-day window better (3/3) than since-previous-quote (2/3).
  Tiny sample → this is a hypothesis; the rule is easy to re-tune later (one constant).

## Rule (option B)
- **Base day** for the main item on morning D = the later of:
  1. the day the yard **moved to its current price** (first quote of the current run of quotes that differ < 0,5% =
     `NOISE_FLOOR_PCT`, i.e. the last real change), and
  2. **D − 14 days** (`config.BASE_MAX_DAYS = 14`, same as `EVIDENCE_WINDOW_DAYS`; a bit longer than the longest measured lag).
- World move = `wm.move(pts, base_day, D)` as today (session before base day → last session before D; VND; SHFE chained).
- A yard that never changed price: base = first quote, capped the same way.
- Everything that reads "since last quote" follows: outlook bucket/label, `gap` ("còn x% nữa"), `recheck` ("Nên xem lại"),
  signals.csv, prediction history. Nothing else in the rules changes (±2%, 1% lean, horizons).

## Changes
1. **Python `site_data`**: `_base_day(prices, today)` (pure, tested) → `_since_last_price` uses it. Card keeps `last_day`
   (last quote) and gets `since_last.base_day` + `since_last.base_kind` ("change" | "cap").
2. **Python `group_data`**: texts say what the % is measured from:
   - change: "từ lúc vựa đổi giá {dm} (51 → 53)"; cap: "trong 14 ngày qua (vựa giữ giá từ {dm})";
   - `threshold_gap`, `_quiet_reason`, outlook `why`, `since.day` → the base day; `since.last_quote` added (schema stays 4, additive).
   - When the lag is known and a ↑/↓ call exists: "vựa thường đổi sau 10–13 ngày → khoảng {cross+min}–{cross+max}"
     (cross = first session the cumulative move passed ±2%). Unknown lag → no range (never invented).
3. **Python `history.mornings`**: base = `_base_day` of the yard quotes before D (same function). Scoring unchanged (yard
   move from the price in force that morning — the same price either way). `signal_log`: add column `base_day`
   (old rows: empty = old rule). A logged row counts as "bot đã ghi" only if its base matches; old-rule rows → "tính lại"
   with the new rule (page already says recomputed rows use today's data).
4. **Web**: "Từ lần báo giá cuối (12/12) đến nay" → "Từ lúc vựa đổi giá (05/12) đến nay" / "Trong 14 ngày qua";
   chart dashed box starts at the base day; detail box line. Text only comes from `site-data.json` where possible.
5. **Backtest (read-only, one-off `cli.py backtest-base`)**: replay every morning since the first quote with old vs new base,
   score per horizon like `history` does → table "trang đúng r/n · cứ đoán giữ giá h/n" for both rules, per group.
   Shown to the user before push; NOT a gate (samples are tiny) — just to see we did not make it clearly worse.

## Tests
- `_base_day`: change inside 14 days; repeat quotes after a change; no change ever; change > 14 days ago → cap;
  noise < 0,5% is not a change; quote today.
- Nhôm fixture (05/12 change, −1,4% / −1,7%) → outlook ↓ "có thể giảm" with "⏱ … khoảng" range; the old rule gave quiet.
- history: logged row with old base → "tính lại"; signals.csv round-trip with the new column.
- Web: existing tests + text with `base_kind` change / cap. Checks: pytest, npm test, lint, build, screenshot.

## Open questions (user)
1. **14 days** as the cap — OK? (Nhôm lag 10–13; Nhớt up to 14; Bình 1–2 → 14 is long for Bình but a change resets it.)
2. A **lower** cap per group from its own lag (e.g. Bình: 2–3 days) — later, when there is more data? (proposed: later)
3. Show the **date range** "vựa có thể đổi khoảng 15–18/12" now (only from 2 samples for Nhôm), or wait? (proposed: show,
   with "từ n lần" next to it)

## Risks
- A yard that looked at the move and chose to hold gets flagged for up to 14 days — accepted (user: tune later).
- More ↑/↓ calls → more "✗ Vựa giữ giá" until data says otherwise; the backtest shows the size.
- Telegram (phase 17) will read the new states — build it after this phase.

## Progress 13/12
- Python: `config.BASE_MAX_DAYS = 14`; `site_data.base_day(yard, day)` → (day, "change" | "first" | "cap");
  `since_last` gets `base_day`, `base_kind`, `cross_day`; evidence `lag.n`. `group_data.base_phrase` / `expect_range`; outlook key
  `expect`; group `since.day` = base day (+ `kind`, `last_quote`, `text`). `history.mornings` uses `base_day` (call `base_kind`);
  a logged row is "bot đã ghi" only if its base matches (old rows: base = last quote). `signals.csv` new column `base_day`.
  `history.recent` measured from the base (`base_text`). Tests: 176 (+9).
- Web (text only): chart "Từ lúc vựa đổi giá 05/12 đến nay", dashed box from the base day; row + detail "⏱ vựa có thể đổi khoảng …";
  mốc note uses `base_text`. Older data (no new keys) falls back to the old wording. Web tests 20, lint, tsc, build ✓.
- Real data 13/12 (built to scratch, `data/` untouched): Nhôm ▼ −3,1% từ lúc vựa đổi giá 05/12, "vựa có thể đổi khoảng
  21/12–24/12 (độ trễ đo từ 2 lần)", Nên xem lại 15/12; Đồng ↘ −1,3% (from its first quote 10/12, before 0%);
  Bình / Sắt / Nhớt changed price 12/12 → unchanged.
- Backtest (scratch script, read-only; same quotes scored per horizon, overlapping, tiny): trang đúng old **27/89** → new **36/89**;
  Nhôm and Bình identical, the gain is Nhớt (1→3/4, 0→2/6, 2→4/6, 3→4/6, 0→2/6). "Cứ đoán giữ giá" unchanged (same quotes).
- Noted, not changed: the row's "1, 3, 5, 7 ngày tới có thể chưa kịp" counts the lag from today, the new range counts it
  from the day the world passed 2% (cross day) — both shown; revisit with more data.
