# Phase 02 — Yard Sheet reader + evidence report

**Priority:** high · **Status:** done 2026-12-10 (68 tests) · **Effort:** ~2h · **Depends on:** phase 01

## Result (2026-12-10)
- `python -m scrapcast.cli report [--sheet-file x.csv]` → `reports/evidence.md`. Review: `reports/code-reviewer-261210-1602-phase-2-evidence-review.md`; findings 1–8, 10–12 fixed with tests (incl. phase-1 COMEX summer-time date bug → 254 COMEX rows re-downloaded, Mon–Fri only now).
- Deviations: (a) when FX history is missing the move stays in source currency and is labelled "chưa tính tỷ giá" instead of None (FX history comes in phase 04); (b) added a fixed 14-day window per change (`EVIDENCE_WINDOW_DAYS`) because yards lag ~1–2 weeks — lag is measured on it; (c) per-source match table; (d) yard source ignored by user choice (finding 9 → observation O7).
- Success criterion "reproduce hand analysis 4/4" dropped: the hand analysis mixed LME and COMEX; strict numbers are in plan.md O1.

## Context
- Sheet CSV: `https://docs.google.com/spreadsheets/d/1kRltuPsAz1sLB_X-tmnW70NtMHTkb5gpm7OIIIsBzLg/export?format=csv&gid=0`
- Columns: Ngày giờ tin, Ngày áp dụng, Nguồn (optional), Mặt hàng, Giá (nghìn đ/kg; nhớt per litre), Tin gốc, Ghi chú.

## Requirements
- Parse comma decimals (`"10,5"` → 10.5) and both `YYYY-MM-DD` and `YYYY-MM-DD HH:MM`.
- Normalise item names (`Bình nhỏ`/`Honda` → `Bình Honda`, trim, case-insensitive). Unknown item → listed in the report, not dropped silently.
- Many sources per item/day → **daily median** per item (`Ngày áp dụng`).
- Evidence must be honest: show counts (n) next to every rate; n < 15 → "chưa đủ dữ liệu".

## World move between two dates (from phase-01 review, finding #8)
- **SHFE:** never compare raw settlements across a contract roll (2701 vs 2702 differ by ~2% = the alert threshold).
  Chain daily returns: move(A→B) = Π over trading days t in (A, B] of value_t / prev_value_t − 1
  (prev_value = previous settlement of the SAME contract). A missing day in between → move = None, not a guess.
  Test with a roll day.
- **LME / FRED / Yahoo:** plain ratio of the two values (continuous series).
- **SUSPECT on read:** one-day move > 4× its 60-day std and the cross-check series disagrees → excluded from signals.
- Convert with FX of each date (max 7 days old, else None).

## Evidence logic (`scrapcast/evidence_report.py`)
For each item, ordered daily prices p₀, p₁, …:
1. **Change event** = day where price differs from the previous yard day by ≥ 0.5% (ignore noise from mixed sources).
2. **World move before it** = driver % change from the previous yard day to the day **before** the event (strictly earlier `as_of_date`, no look-ahead).
3. **Direction match** = sign(yard change) == sign(world move) and |world move| ≥ 1%.
4. **Lag** = days between the first day the cumulative world move crossed 2% and the event day.
5. **Baseline** = "no change" rule; report how often it would have been right on all yard days, next to the match rate on change days.
6. **Pass-through ratio** = yard price ÷ driver (VND) per day; report its mean and spread (stable ratio = usable).

## Output
- `reports/evidence.md` (regenerated each run): per item — n changes, matches, median lag, ratio, progress bar to 15 / 25 changes, table of each event.
- Short summary string reused by the Telegram message.

## Steps
1. `yard_sheet_reader.py`: download CSV, parse, normalise, daily median + tests (fixture = today's export).
2. `evidence_report.py` + tests on a **synthetic dataset with known answers** (e.g. world −5% on day 10, yard −5% on day 17 → lag 7, match).
3. `cli.py report` writes `reports/evidence.md`.
4. Run on the real Sheet; check numbers by hand against today's manual analysis (aluminium 4/4 matches, lag ~1–10 days).

## Todo
- [ ] sheet reader + tests
- [ ] evidence logic + synthetic tests
- [ ] report command
- [ ] manual cross-check vs 2026-12-10 analysis

## Success criteria
- Report for the real Sheet reproduces today's hand analysis for aluminium; every number shows its n.

## Risks
- Item spelling drift in the Sheet → normalisation table in `config.py`, unknown names surfaced in the report.
- Prices from different yards look like changes → daily median + 0.5% noise floor; revisit when more data.
