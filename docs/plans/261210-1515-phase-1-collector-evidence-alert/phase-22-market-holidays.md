# Phase 22 — Market holidays are not missing data

Date: 2026-12-31. Status: **code done 2026-12-31, waiting for user push.** User approved all 3 steps.

## Result (2026-12-31)
- **SHFE 2027 dates added after code review:** without them 01/01/2027 would show "chưa có giá phiên 01/01", a session that never took
  place. Source: SHFE 公告〔2026〕302号 (18/12/2026), 18 closed weekdays incl. Tết 05/02–13/02; read in two full-text reprints
  (Eastmoney, BOC International Futures), and cited by SHFE's own New Year notice of 28/12.
- 216 Python tests (205 + 11 new), web 23 tests + lint green.
- Replay of 18–30/12 with the real code: "?" on 26–30/12 went 22 → 12, as planned; the other 133 calls are identical.
- Page data with vs without the holiday list: 39 of 19,621 values differ, all from the 25–29/12 closure (unknown → 0%).
  Side effect: Bình Honda / Bình tải "cùng chiều" gets one more measured change (yard rose on 29/12 while LME was closed → not a match).

## Why (evidence)
- `data/signals.csv`: 22 rows show "?" on the mornings 26/12 → 30/12 (3 + 3 + 3 + 3 + 10).
- LME was closed on 25/12 and 28/12 (LME Notice 26/231, 21/09/2026). `world_moves.py` only knows weekends:
  - `_weekdays_between` counts a closed weekday as a missed session → "collector gap?" → `None`;
  - `last_index_before` allows 5 calendar days (`MAX_STALE_DAYS`); 24/12 → 30/12 is 6 days → `None` for every LME item.
- "?" mornings are never scored, so each holiday loses data points.

## What the fix does and does not solve
Replay of 18–30/12 with only the prices fetched before each 06:30 run. The replay without the fix equals `signals.csv` for
every LME and SHFE item (5 small differences, all Nhớt, from the Brent fill; not related).

| Mornings | "?" now | "?" after fix | Why the rest stay "?" |
|---|---|---|---|
| 26, 27, 28/12 | 9 | 9 | the real 24/12 session reached our source only on 28/12 23:30 UTC |
| 29/12 | 3 | 0 | |
| 30/12 | 10 | 3 | the 29/12 session was not published yet at 06:30 |
| **Total** | **22** | **12** | |

- 30/12 with the fix: Nhôm −1,5%, Xingfa / Đà xô / Đà trắng −2,3%, Bố / Máy xô −1,5%, Bình tải +0,6%.
- The 12 left are honest "?": a session took place and we did not have its price. They must NOT become 0%.
  Only their text is wrong today ("có thể lỗi thu thập") → step 3.

## Rule (one sentence)
A weekday on which that market was officially closed counts like a weekend; every other missing weekday is still "?".

## Steps
1. `config.py`: `MARKET_HOLIDAYS = {"LME": frozenset({...})}` with the source in a comment. Dates from LME Notice 26/231:
   2026-12-25, 2026-12-28, 2027-01-01, 2027-03-26, 2027-03-29, 2027-05-03, 2027-05-31, 2027-08-30, 2027-12-27,
   2027-12-28, 2028-01-03. Dates before 25/12/2026 are not needed (no yard "?" there), so old numbers do not move.
2. `world_moves.py`: `Point` gets `market: str = ""`, set in `load_points` from the series key (`LME_…` → `LME`).
   `_weekdays_between` and `last_index_before` skip that market's closed days. No caller changes; a point without a market
   behaves exactly as today.
3. `group_data._quiet_reason`: when exactly one session is missing, say "chưa có giá phiên dd/mm của <sàn> (nguồn ra chậm)"
   instead of "có thể lỗi thu thập". Two or more missing sessions keep the current text. Text only.
4. Note in HANDOFF (change log + yearly reminder: add the 2028 list when LME publishes it, ~09/2027).

## Tests (pytest)
- LME closed 25/12 + 28/12: move from 25/12 to 29/12 = 0%, "không có phiên giao dịch nào ở giữa".
- LME value of 24/12 is still usable on 30/12 and 31/12 (7 days − 2 closed = 5, the limit), not on 01/01 (limit still 5 days, holidays excluded).
- 24/12 missing (a real session) → still `None`.
- Same dates on an SHFE or Brent series → behaviour unchanged.
- Text: one missing session → "chưa có giá phiên 24/12"; two → current text.
- All 205 current tests stay green; `cd web && npm test && npm run lint` green (no web change expected).

## Trade-offs
- A closed market now shows "đứng yên 0%" right after a yard quote, and that call is scored — same as weekends today.
- Past "?" rows in `signals.csv` stay "?": the log keeps what the page really showed.
- The forecast rule (±2%, 1/3/5/7/10 days, world sources) does not change, so Giai đoạn 1 measurements stay comparable.

## Not in this phase
- LME prices arrive after the 06:30 run (usually fetched ~02:00–04:00 UTC the next day), so the morning call is one session behind.
  Changing the run time is a separate decision.

## Open question for the user
- Step 3 (clearer text for late prices): include it in this phase? Recommended: yes, small and text only.
