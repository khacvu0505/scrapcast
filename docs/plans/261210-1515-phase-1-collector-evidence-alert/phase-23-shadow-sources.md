# Phase 23 — Test other world sources in the background ("chạy ngầm")

Date: 2026-12-31. Status: **live since 2026-12-31** (`5c76031`; the section shows in `evidence.md` after run 52941797070).

## Why (evidence, measured 31/12)
Same rule as the page (±1% / ±2%, phase 18 base), only the world source is swapped. "Right / yard quotes scored".

| Item | Source | 3 days | 5 days | 7 days | 10 days |
|---|---|---|---|---|---|
| Bình Honda | LME lead (now) | 4/12 | 3/12 | 2/12 | 2/12 |
| | **SHFE lead** | 7/12 | 8/12 | 8/12 | 6/12 |
| | always "giảm" | 7 | 8 | 9 | 10 |
| Nhôm | LME (now) | 2/11 | 4/11 | 3/11 | 4/10 |
| | SHFE aluminium | 2/11 | 5/11 | 6/11 | 5/10 |
| | SHFE cast alloy | 3/11 | 3/11 | 4/11 | 6/10 |
| | COMEX aluminium | 3/11 | 6/11 | 7/11 | 7/10 |
| | always "giữ giá" | 7 | 7 | 5 | 4 |
| Xingfa | LME (now) | 8/9 | 6/9 | 3/9 | 1/9 |
| | SHFE aluminium | 5/9 | 3/9 | 4/9 | 4/9 |
| | SHFE cast alloy | 6/9 | 4/9 | 6/9 | 3/9 |
| Đồng mô tơ | LME (now) | 6/6 | 4/5 | 3/3 | 2/3 |
| | SHFE copper | 4/6 | 3/5 | 3/3 | 2/3 |

- SHFE lead beats LME lead both before and after 14/12, and caught the rise to 21 on 29/12. Bình tải moves with Bình Honda, so it is
  not extra proof.
- Not proven: 8 real price changes for Bình Honda, 4 for Nhôm, and several sources were tried on the same data (one can win by luck).
- Đồng: the current source is already the best one → no test needed.
- Rejected: SHFE fuel oil for Nhớt (5 days: 3/9 vs Brent 7/9).

## Rule (one sentence)
The bot scores the candidate sources next to the current one, in `data/evidence.md` only; the page, Telegram and `signals.csv` do not change.

## Decision rule, fixed now (before seeing the new data)
Only quotes from **2027-01-01** on count as the test; older quotes were used to pick the candidates and are shown separately.
Switch an item's source only when all are true:
1. the item has ≥ 15 price changes in total, and ≥ 8 of them since 01/01/2027;
2. at 5 days, on the same new quotes, the candidate is right more often than the current source, "giữ giá" AND "luôn giảm";
3. at 3 and 7 days it is not worse than the current source.
Then: propose it to the user, one item at a time. Never automatic.

## Steps
1. `sources/shfe_daily.py`: add `pb_f → SHFE_PB`, `ad_f → SHFE_AD`. Same daily file as today, so no extra daily request.
   They are not in `ITEM_DRIVERS`, so like `BRENT_YAHOO` they are stored but not shown on the web.
2. Backfill once from 2026-10-26 (~48 small requests, 3 weeks before the first Bình quote): `backfill --from 2026-10-26` sees those days as
   incomplete and fetches them again; stored values stay the same. Run after `git pull`, so the CSV does not conflict with the bot.
3. `config.py`: `SHADOW_SOURCES = {"Bình Honda": ("SHFE_PB",), "Bình tải": ("SHFE_PB",), "Nhôm": ("SHFE_AL", "SHFE_AD", "COMEX_ALI"),
   "Xingfa + sàn cont": ("SHFE_AL", "SHFE_AD")}` and `SHADOW_FROM = "2027-01-01"`.
4. New `shadow_report.py`: for each item, current source + candidates, using `history.mornings` / `score_rows` (no second copy of the
   rule); counts right / n at 3, 5, 7, 10 days, plus "giữ giá" and "luôn giảm", split before / from `SHADOW_FROM`. All sources are
   recomputed the same way and scored on the SAME quotes (a quote where one source is "?" is left out for all).
5. `evidence_markdown.py`: one section "So sánh nguồn thử nghiệm (chưa dùng trên trang)" + how many new price changes are still needed.
6. HANDOFF: note the test, the decision rule and the check date.

## Tests (pytest)
- Parser reads `pb_f` and `ad_f`; a file without them → still OK (noted in the log), the other series are stored.
- `site-data.json` content is identical with and without the new series (nothing leaks to the page).
- Shadow table: known small example → expected counts; "?" on one source removes the quote for all; the split date works.
- `signals.csv` rows are identical with and without `SHADOW_SOURCES`.
- All current tests stay green.

## Trade-offs
- Fairness: LME and COMEX prices for a day arrive after the 06:30 run, SHFE before it. The recomputed table gives LME/COMEX that extra
  session, so it is slightly generous to them and strict for SHFE.
- If the SHFE file stops listing lead or cast alloy, the log says `missing_test_only=…`; status stays OK (changed after code review:
  PARTIAL would have shown SHFE as failed on the page, and made old days look incomplete to `backfill`).
- The test needs price changes: with 4–8 changes in ~6 weeks, expect a decision around **02–03/2027** (estimate, not measured).

## Result (2026-12-31)
- Backfill run locally by Claude: 48 SHFE days, +96 rows (SHFE_PB, SHFE_AD) and +1 newer Brent price (BZ=F 30/12); 0 old values changed.
- Page data on the real Sheet: identical with and without the two new series. The Brent price alone moves Nhớt from "? Chưa đo được" to
  "Chưa có tín hiệu" (the next bot run would have fetched it too).
- The table in `evidence.md` gives the same counts as the "Why" table above.
