# Phase 16 — One outlook for the next 10 days; the day count only picks how past calls are scored

**Priority:** medium · **Status:** **code done 12-12, not pushed** — mockup v1 approved (`phase-16-mockup-one-outlook.html`);
open questions taken as proposed (row shows "độ tin", history default 3 days) · **Effort:** ~1–1.5h · **Depends on:** 13, 14

## Update 12-12 (user: "10 ngày max không đảm bảo được")
- Wording: no promise for 10 days. Panel title "DỰ KIẾN HÔM NAY (dd/mm)" + "Tính lại mỗi sáng 06:30 … có thể đổi ngay ngày
  mai, không phải lời hứa cho 10 ngày". Detail box: "Một dự kiến cho hôm nay, tính lại mỗi sáng". Chart "dự kiến hôm nay",
  table "DỰ KIẾN HÔM NAY", section titles without "TRONG N NGÀY", footer reworded.
  → Later the same day the user read "DỰ KIẾN HÔM NAY" as a forecast for today: renamed to **"DỰ KIẾN GIÁ VỰA CÁC NGÀY TỚI"**
  ("Lập sáng nay dd/mm … tính lại mỗi sáng 06:30 …"), headline "Các ngày tới: …", detail "các ngày tới (lập dd/mm)",
  table "DỰ KIẾN CÁC NGÀY TỚI", chart "dự kiến các ngày tới".
- Clarity pass (user ok, after `87c5d6c`): (1) a reason + distance shared by ≥ 2 quiet rows is said once above them
  (`group-view.sharedReason`); rows keep only "Nên xem lại: <when>" (the why stays in the detail box); (2) "Lập dd/mm lúc
  HH:MM" from `generated_at` (a manual afternoon run is not "sáng nay"); (3) dropped "▲ Tăng: không có · ▼ Giảm: không có";
  (4) Python `threshold_gap(pct, last_day)` says what the 2% is measured from: "… so với lúc vựa báo giá 12/12";
  (5) detail table: dropped "lần chấm tới: nếu vựa báo giá ngày …"; (6) "độ tin thấp · mới so được 3/15 lần".
  Tests: Python 160, web 18 (+1); build OK with old and new data.
- Decision (user, 12-12): "Nên xem lại" stays **recomputed every morning from the latest world data**, counted from
  today — it moves earlier when the world nears the line and slides later while the world stays flat. A date frozen
  until reached was rejected ("đứng yên tới ngày cố định là sai"). The box says so in one line.
- Noted, not changed (scoring = wait for data, ~02–03/2027): history scores 1–2% "nhẹ" calls as up/down while the panel
  calls < 2% "chưa có dấu hiệu rõ".
- New: **how far from a ↑/↓ call** (so the user knows when to look again). Python `group_data.threshold_gap` → outlook key
  `gap` (additive, schema stays 4): "còn 0,3% nữa là ↓ giảm" / "thế giới cần đổi thêm 2% (tăng hoặc giảm) …" / "" when
  unknown or already a call. Shown under each DỰ KIẾN row and in the detail box. +8 Python tests (157).
- Checked the signal state with an illustrative data copy (`SITE_DATA_FILE`, Nhôm −2,5%, not committed): ▼ section,
  "1, 3, 5, 7 ngày tới có thể chưa kịp", "vựa kịp đổi giá?" column (4× chưa kịp, 10 ngày kịp).
- Telegram alert when the outlook changes: user wants it, **later** (phase 03 to be re-planned on top of groups).
- New, user asked "web phải nói khi nào nên vào xem lại": **"Nên xem lại"** per group (Python `group_data.recheck` →
  `groups[].recheck = {day, when, text}`, additive). Rule (config, written before trying it): web can change only on
  Tue–Sat mornings (`CHECK_WEEKDAYS`); signal or ≥ 1% → next such morning; < 1% → first morning by which ≥ 25%
  (`RECHECK_CHANCE`) of the stored n-session windows of that world series moved at least the remaining gap, max 5
  (`RECHECK_MAX_SESSIONS`); Brent → "sau lần EIA ra số Brent tới". No holidays. Web: one box "Nên xem lại sớm nhất: …
  (nhóm) — hoặc ngay khi vựa báo giá mới" (`group-view.nextLook`) + a line per row + the detail box.
  12-12 real data: Nhôm, Đồng → thứ Năm 17/12 (≈ 3 phiên); Bình, Sắt → thứ Bảy 19/12 (đổi chậm); Nhớt → EIA.
  Tests: Python 160 (+3), web 17 (+1); build OK with new data and with the old committed data (fields absent).

## Progress (12-12)
- Done as listed below. Small differences from the mockup: panel title "DỰ KIẾN 10 NGÀY TỚI"; the slow-yard hint on a
  row lists the horizons Python marked "watch" (`group-view.lateHorizons`) instead of a fixed "lag > 3" rule.
- Checks: `npm test` 16/16 (+1 test `lateHorizons`), `npm run lint` clean, `next build` (PAGES_BASE_PATH=/scrapcast) OK,
  texts present in `out/index.html`. The signal state ("vựa kịp đổi giá?" column) cannot be seen on 12-12 data (no group
  has a ≥ 2% move) — check it the first day a group shows ↑/↓.

## Why
User (12-12): the "1 / 3 / 5 / 7 / 10 ngày tới" buttons in DỰ KIẾN look the same whatever you pick. True: every
horizon uses the same number (world move since the last yard quote, `group_data.outlook`), so the direction is the same.
The only differences are (a) "đúng x/y" per horizon, (b) "⏱ có thể chưa kịp" when there is a signal and the yard's
usual lag is longer than N (only Nhôm 10–13 days, Nhớt 4–14). Five identical badges read as five forecasts.
A rule that really differs per horizon is **not** in scope: backtest 12-11 was worse, and the accuracy roadmap says no
rule changes before ≥ 15 price changes per group (~02–03/2027).

## Change (web only — no Python, no data change, `site-data.json` schema 4 unchanged)
1. **DỰ KIẾN panel** (`outlook-panel.tsx`): drop the horizon buttons. One row per group: badge · world move (or quiet
   reason) · "độ tin <level> (n/15) · chi tiết ›". Sections ▲ / ▼ / CẦN ĐỂ Ý (lean only) / CHƯA CÓ GÌ, computed with
   the longest horizon (10) so a slow-lag signal is not hidden in "CẦN ĐỂ Ý". A signal on a slow group (lag min > 3)
   gets a hint "⏱ vựa thường đổi sau a–b ngày: có thể chưa thấy ngay".
2. **Detail box** (`group-detail.tsx`): badge once in the header + the sentence "Một dự báo cho cả 10 ngày tới …".
   Table "Các lần trước, dự báo kiểu này đúng bao nhiêu?": one row per N with "đúng r/n" (+ small bar), "nếu cứ đoán
   giữ giá h/n", and only when there is a signal a column "vựa kịp đổi giá?" (kịp / ⏱ có thể chưa kịp / chưa biết).
   Reasons list unchanged.
3. **Chart** (`group-chart.tsx`): future band fixed at 10 days; label "Dự kiến: …" instead of "N ngày tới: …".
4. **Group table** (`group-table.tsx`): header "DỰ KIẾN" (no N), outlook taken at 10.
5. **"Dự kiến các lần trước"** (`prediction-history.tsx`): gets its own "Chấm sau: 1 / 3 / 5 / 7 / 10 ngày" buttons
   (default 3), since that is where N changes the result. Group still follows the DỰ KIẾN panel.
6. `group-report.tsx`: `horizon` state moves to the history section only; the rest uses the longest horizon.

## Open questions for the user
- Row right side: "độ tin thấp (6/15)" (horizon-free) instead of "đúng 3/7" — OK?
- Default for the history buttons: 3 days (as today)?

## Check
`npm test` (+ update tests that pass a horizon), `npm run lint`, `next build` on committed data; click through on dev
server (all groups, history buttons, light/dark, 500 px, no horizontal scroll).
