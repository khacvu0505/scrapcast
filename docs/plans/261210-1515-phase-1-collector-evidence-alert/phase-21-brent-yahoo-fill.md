# Phase 21 — Nhớt: fill the FRED gap with Yahoo BZ=F moves

Date: 2026-12-18. Status: **code done 2026-12-18, waiting for user push.** User approved both recommendations:
fill only the gap (not a full switch), and score the filled mornings (from 18/12 on).

## Result (2026-12-18)
- 205 Python tests (198 + 7 new in `tests/test_brent_fill.py`), web 23 tests + lint green.
- Replay of mornings 12–17/12 using only data fetched by 23:59 UTC the day before: the replay without fill matches
  `signals.csv` exactly (5 × "?", then −1,3 on 17/12). With fill: **3 of the 5 "?" mornings get a number**
  (12/12 −0,8 · 14/12 0,0 · 16/12 −0,3). 13/12 and 15/12 stay "?": Yahoo itself had not stored the needed session by 06:30.
- Still "?" for ~1–2 mornings right after the yard changes Nhớt (no session after the new base yet) — expected.
- Trade-off: the Brent chart line and the "latest Brent" value also use the filled points (not labelled there; only the
  outlook "why" line says "tạm tính theo Yahoo BZ=F"). Past "?" mornings stay "?" (`history.mornings` keeps what was logged).

## Why (evidence)
- `data/signals.csv`: Nhớt world % was **"?" on 6 of 8 mornings** (11/12 → 16/12). Only 17/12 and 18/12 had a number.
- Cause: FRED `DCOILBRENTEU` (EIA) publishes in weekly batches. On 16/12 23:30 UTC the store got 11/12–15/12 in one go;
  before that the last FRED day was 08/12. `world_moves.move` then has no session after the base → "collector gap?" → `None`.
- Yahoo `BZ=F` is already stored every day as `BRENT_YAHOO` (phase 10, data only) and was 1 day behind: 11/12 stored 13/12,
  15/12 stored 16/12, 16/12 stored 17/12 (`data/world_prices.csv` fetched_at).
- "?" mornings are **not scored** (`history.score_rows` → status "unknown"), so the group that matches best
  (Nhớt: cùng chiều 5/5, 5-day calls 5/7 vs "giữ giá" 0/7) loses most of its data points.
- Known risk (phase 10): FRED spot vs BZ=F futures — same direction 56/68 days, correlation 0.71, levels ~10% apart.
  → use **only BZ=F % moves**, never its level.

## Rule (one sentence)
After FRED's last day, add temporary Brent points = FRED last value × (BZ=F that day ÷ BZ=F on FRED's last day).
When real FRED days arrive, they replace the temporary ones (FRED always wins).

## Steps
1. New `collector/scrapcast/brent_fill.py`: `extend(rows) -> rows` (in memory only; the CSV is never changed).
   - Find FRED's last day F. Yahoo anchor = BZ=F on F (or the last BZ=F day ≤ F, at most 3 days back; else do nothing).
   - For each BZ=F day > F: add `("BRENT_FRED", day)` with value = FRED[F] × BZ[day] / BZ[anchor],
     `source = "yahoo-fill"`, same unit `USD/bbl`.
2. `cli.py` `site` and `report`: call `brent_fill.extend` right after `store.load_rows()` (both see the same series).
3. Page text: when the Nhớt move uses any `yahoo-fill` day, add to the "why" line:
   "số sau dd/mm tạm tính theo Yahoo BZ=F (EIA chưa ra)". The `BRENT_NOTE` "(EIA ra số theo tuần)" stays for the
   case where Yahoo is missing too.
4. Scoring: unchanged. `history.mornings` already keeps the % the page showed that morning (from `signals.csv`) when the data
   changes later, so a morning is scored on what the user saw.

## Tests (pytest)
- No BZ=F rows → rows unchanged.
- FRED last 08/12, BZ=F 08/12–16/12 → 6 new FRED points, scaled by BZ=F % (not level).
- BZ=F missing on F but present 1 day earlier → anchor on that day; > 3 days → no fill.
- A real FRED day that also has a BZ=F day → FRED value kept, no fill for that day.
- Nhớt outlook with a gap fixture → a % instead of "?", and the "tạm tính theo Yahoo" note is present.
- All 198 current tests stay green; `cd web && npm test && npm run lint` green (no web change expected).

## Open questions for the user
1. **Fill vs switch:** fill only the gap (recommended) or move Nhớt fully to BZ=F? Full switch changes the 5/5 history base.
2. **Score the filled mornings?** Recommended: yes (otherwise Nhớt keeps losing ~3 of 4 mornings). Trade-off: in Giai đoạn 1
   the roadmap said "don't change the world source"; this is a source *fill*, but it is still a change → write it in the
   HANDOFF change log with the date so phase 2 can separate before/after 18/12.

## Item 3 result (Nhôm delay rule) — tested 2026-12-18, NOT changing the site
Backtest in a scratch copy (`history.mornings` calls, current Sheet; lag = today's measured lag, so slightly optimistic).
Scored report-days (overlapping, not independent):

| Group | Lag now | Horizon | Current | "Giữ giá" | A: h < lag.min → hold | B: world shifted by lag |
|---|---|---|---|---|---|---|
| Nhôm | 10–13 (n=2) | 1 / 3 / 5 / 7 / 10 d | 1/8 · 1/8 · 3/8 · 2/8 · 3/7 | 5 · 5 · 5 · 3 · 2 | 5 · 5 · 5 · 3 · 3 | 5 · 5 · 5 · 3 · 2 |
| Nhớt | 4–14 (n=5) | 1 / 3 / 5 / 7 / 10 d | 4/6 · 2/6 · 5/7 · 5/7 · 3/7 | 1 · 0 · 0 · 0 · 0 | 1 · 0 · 5 · 5 · 3 | 1 · 0 · 0 · 0 · 1 |
| Đồng | 2 (n=1) | 1 / 3 d | 3/4 · 3/3 | 2 · 1 | 2 · 3 | 3 · 3 |

Reading: a delay rule helps Nhôm (it becomes "giữ giá") but **hurts Nhớt badly** (1-day 4 → 1). Same as the 12-11 test.
A Nhôm-only rule would be tuning to ~3 price changes → against the roadmap ("không chỉnh cho vừa vài lần lẻ").
**Decision proposed:** keep rules; re-run this script when Nhôm has ≥ 15 changes (script idea: spy on `history.build`,
re-score with rules A/B). Next real check: does Nhôm máy drop in 21–24/12?
