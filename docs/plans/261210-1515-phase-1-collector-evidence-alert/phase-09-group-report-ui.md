# Phase 09 — Group report page (outlook 3/5/7/10 days, by group)

**Priority:** high (user finds the current home page hard to read) · **Status:** code done 2026-12-11 (steps 1–6, review fixed) — waiting for user click-test + push · **Effort:** ~5–6h · **Depends on:** phases 06, 07 (phase 08 not required, but makes the numbers VND-correct)

Mockup approved in direction by the user: [`phase-09-mockup.html`](phase-09-mockup.html) (open in a browser; real data up to 10/12).

## Why
Screenshot review of the current home page (10/12, localhost:3001):
- No direct answer at the top. The only signal item (Nhớt) is the **last** of 13 cards.
- A 10-row world price table comes first; its 4 SHFE rows are all "?".
- Every card repeats jargon ("khớp chiều 1/3 · 14 ngày 2/3 · trễ ~12 ngày", "không có phiên giao dịch nào ở giữa"); 11/13 cards say "0/15 chưa đủ dữ liệu".

## Decisions (user, 2026-12-10)
1. The page forecasts **direction per group**, not per item and **not a price**. Item prices stay visible inside each group (expand row).
2. Groups (one world driver each):
   | Group | Items | Driver | Main item |
   |---|---|---|---|
   | Nhôm các loại | Nhôm, Xingfa + sàn cont, Đà xô, Đà trắng (6063), Máy xô, Máy lốc dầu, Bố thắng xe máy | LME_AL_3M | Nhôm |
   | Đồng | Đồng mô tơ, Đồng phế | LME_CU_3M | Đồng mô tơ |
   | Bình ắc quy | Bình Honda, Bình tải | LME_PB_3M | Bình Honda |
   | Sắt | Sắt | SHFE_RB | Sắt |
   | Nhớt | Nhớt | BRENT_FRED | Nhớt |
3. **Rule B:** a group follows its **main item** = the item quoted most often (ties: first in the list). The group's signal, starting day, evidence, lag and track record are the main item's (all already computed today). Re-quotes of minor items do not reset the group.
4. Forecast marks **3 / 5 / 7 / 10 days** (max 10, unchanged). Thresholds unchanged: **±2%** = có thể tăng/giảm; new **1–2%** = nghiêng; < 1% = chưa có gì.
5. "Cần để ý" = a ±2% signal, but the chosen mark is shorter than the main item's shortest past lag (e.g. Nhớt lag 4–12 days → at 3 days "có thể chưa kịp").
6. Look-back periods: 7 / 14 / 30 days, 3 months, since 1 Jan, plus "so với kỳ trước".

## Page layout (home `/`)
1. **Outlook panel** — horizon picker (3/5/7/10), then (user 10/12, improvements 1–5):
   - **one-sentence answer** first: "3 ngày tới: chưa nhóm nào chắc tăng hay giảm. Để ý Nhớt (có thể tăng, nhưng vựa thường chậm 4–12 ngày) và Nhôm các loại (nghiêng giảm)."
   - **only non-empty columns** are drawn (▲ Có thể tăng · ▼ Có thể giảm · ⏱ Cần để ý); empty ones collapse into one line "▲ Tăng: không có · ▼ Giảm: không có".
   - group card = **short labelled rows** (Thế giới · Vựa thường đổi sau · Lần trước · Độ tin) instead of a paragraph; green ▲ / red ▼ arrow shows the direction; stronger signals (≥ 2%) before leans (1–2%).
   - "Chưa có gì" = **one line per reason**: "Đồng · Bình ắc quy · Sắt — vựa vừa báo giá hôm nay (10/12)".
   - Later: "đã đúng x/y lần ở mốc N ngày" per card. Not chosen yet: counts on the horizon buttons, confidence as a small bar.
2. **Period picker** + "so với kỳ trước".
3. **Chart** of the selected group (user 10/12: yards quote only every few days, so no continuous yard line):
   - **No "= 100" index** (user found it hard to read). **One chart, real prices:** the world driver as a daily line in its own unit;
     each yard quote of the main item is a **dot placed ON the world line** on its quote day (user 10/12), with the **yard price** written next to it
     (hollow dot = price carried in from before the period; tooltip lists every item quoted that day). No yard line between dots: the price in between is unknown.
   - Between each pair of consecutive quotes: a colored band across both panels — green = cùng chiều, red = ngược chiều, grey = world moved < 1% — labelled "Thế giới −13,3% / Vựa +9,5% / ngược chiều" (world = session before each quote day; numbers from the existing evidence intervals in Python).
   - Grey zone on the right = the chosen 3/5/7/10 days ahead; the direction is shown as a badge next to the panel title, not drawn as a price.
   - (user 10/12, improvements 1–4) **Dashed box "Từ {last quote} đến nay: {world} +2,2% → {outlook}"** = the stretch the forecast is based on;
     **one summary sentence** above the chart instead of number boxes ("Trong 3 tháng: vựa báo giá Nhớt 3 lần, 10,5 → 11,7 (+11,4%) · Dầu Brent 121 → 101 (−16,2%) → ngược chiều");
     **group tabs** right above the chart; dots closer than ~40 px share **one label "11,5 → 11,7"**.
   - (user 10/12, Sắt chart looked broken) **Minimum y range ±4%** around the middle, so a −0,4% move does not look like a crash;
     Vietnamese number format on the axis; where the world series starts after the range start: grey area "Chưa có giá {world} trước dd/mm"
     and the summary says "(chỉ có từ dd/mm)".
   - (user 10/12, labels overlapped once Nhớt 09/12 was added) Band labels are drawn **inside the chart only when there is room** (≥ ~110 px, never overlapping);
     **every** interval is always listed under the chart as a colored chip ("01/12→09/12: thế giới +2,2%, vựa +2,6% · cùng chiều").
     The "since the last quote" box is an outline only; its text is a line under the summary
     ("Từ lần báo giá cuối (09/12) đến nay: chưa đo được — chưa có phiên Dầu Brent nào sau ngày đó (FRED thường trễ 1–2 ngày)").
   - Later ideas (not chosen yet): dim the part before the first yard quote; world price in VND in the tooltip after the phase 08 backfill; "so với kỳ trước" either removed from this area or drawn as a faint line.
4. **Group table** (5 rows, sorted up → down → watch → quiet): group yard change in period, number of change days, world change, outlook + reason, confidence. Click → expand item prices (last quote, date, change vs previous quote; link to `/item/[slug]/`).
5. Short "Cách đọc" note. World price table ("Thị trường hôm nay") moves to `/sources/` (see open question 1).

## Data (Python computes every number; web only displays)
New key `groups` in `data/site-data.json`, `schema_version` 2 → **3** (additive; `items`, `market` stay):
```jsonc
"groups": [{
  "key": "al", "name": "Nhôm các loại", "driver": "LME_AL_3M", "main": "Nhôm", "items": ["nhom", "xingfa-san-cont", ...],
  "since": { "pct": -1.1, "day": "2026-12-05", "fx_included": false },   // = main item's since_last
  "outlook": { "3": {"bucket": "lean", "dir": -1, "reason": "..."}, "5": {...}, "7": {...}, "10": {...} },
  "lag": {"min": 10, "max": 13}, "match": [2, 3], "evidence_n": 3,
  "track": { "3": {"n": 0, "correct": 0}, ... },                          // = main item's horizon_scores
  "index": [["2026-11-19", 100.0], ["2026-11-27", 94.5], ...],            // group yard index (median % of items re-quoted that day)
  "periods": { "7": {"yard_pct": 3.9, "yard_from": null, "world_pct": 0.1, "change_days": 1,
                     "prev": {"yard_pct": ..., "world_pct": ..., "change_days": ...}}, "14": {...}, "30": {...}, "91": {...}, "ytd": {...} }
}]
```
- Reasons are built as text in Python so the web never re-derives numbers.
- "?" stays `null`; `yard_from` = first quote inside the period when there is none before it.

## Progress
- 2026-12-11: steps 1–3 done (125 tests). `config.ITEM_GROUPS` + `LEAN_PCT`; `group_data.py`; `web_data` adds `groups` + `lean_pct`, `schema_version` 3.
  Notes: table "Thế giới" % is in **VND** (same as signals); the chart sentence uses the series' own unit (what the line shows) —
  e.g. Nhôm 30 days: LME −8,2% USD, −7,0% VND (USD/VND +1,3%). Table "Vựa" = group index (median of re-quoted items);
  chart sentence = main item only.
- 2026-12-11: steps 4–6 done. Web: `lib/group-view.ts` (+ tests), components `group-report`, `outlook-panel`, `period-picker`,
  `group-chart`, `group-table`, `outlook-badge`; new home `/`; "Thị trường hôm nay" moved to `/sources/`; `item-card.tsx` removed (unused).
  Checks: pytest 126, web test 14, tsc + lint clean, `PAGES_BASE_PATH=/scrapcast next build` OK; headless Chrome screenshots
  (desktop dark + light, 500 px wide). NOT tested by clicking (headless): tab / period / horizon switches.
- Code review (subagent) → fixed: (1) chart plugins were captured once by react-chartjs-2 → stale bands/labels and a possible crash
  after switching group/period → `<Line key=…>`; (2) bands cut at the period start kept full-interval numbers under a shorter date →
  text keeps the real `from`, only the shading is cut (`drawFrom`); (3) flat yard + world move was "ngược chiều" → new kind
  `yard_flat` ("vựa chưa đổi giá"); (4) world "?" was "đứng yên" → kind `unknown`; (5) SHFE chained line printed made-up prices →
  `_chained_levels` back-adjusted (last point = real latest settlement); (6) null shown as 0 → "?"; (7) collector gap reworded as
  normal for metals → only Brent gets the "EIA weekly" wording; (8) table "(theo VND)" when FX missing → `world_fx` + note.

## Steps (one at a time; tests after each; user can review between steps)
1. `config.py`: `ITEM_GROUPS` (table above) + `LEAN_PCT = 1.0`. Test: every item in `ITEM_DRIVERS` is in exactly one group with the same driver.
2. `collector/scrapcast/group_data.py`: main item, outlook per horizon, group index, period stats (+ previous period). Unit tests with small hand-made series (incl. rule B, "cần để ý", `null` cases, median step).
3. `web_data.py`: add `groups`, bump `schema_version` to 3; test. Regenerate `data/site-data.json`.
4. Web types (`lib/site-data.ts`) + components: `outlook-panel.tsx`, `period-picker` (client state), `group-chart.tsx` (reuses Chart.js + `chart-index.ts`), `group-table.tsx` (expandable). New home page; move `MarketToday` to `/sources/`.
5. Web tests (`npm test`), `npm run lint`, `PAGES_BASE_PATH=/scrapcast npx next build`; screenshot check desktop + phone width.
6. Code review → fix → update HANDOFF + plan.md → hand-over commands for the user.

## Not in scope
- Predicting a price or a % for the yard (no data to support it).
- Changing thresholds, horizons, or the signal log format (signals stay per item; group track record = main item's).
- Telegram alerts.

## Risks
- Main items have few quotes (Nhôm 4, Bình Honda 6, Đồng mô tơ 1) → everything shows "độ tin: thấp" for weeks. Honest, but the page may look empty of confident answers.
- Lag ranges come from 1–3 cases → "cần để ý" timing is a rough guide; the text says so.
- Group yard index uses the median of re-quoted items; with 1–2 items per day it is just that item's change.
- `schema_version` 3: the web refuses old JSON → Python and web must ship in the same push (the push workflow regenerates the JSON, so this holds).

## Answered (user 2026-12-11: "như đề xuất")
1. World price table ("Thị trường hôm nay") → **moves to `/sources/`**.
2. Detail pages → **keep `/item/[slug]/` as they are**.
3. Build order → moot: phase 08 backfill was pushed 2026-12-10, numbers are already in VND.
