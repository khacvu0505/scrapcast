# Phase 13 — "Dự kiến các ngày trước" (prediction history on the home page)

**Priority:** medium · **Status:** **code done 2026-12-11** (not committed) — mockup v6 approved; user: under the group table, keep "tính lại" rows, keep the đúng/sai scoring · **Effort:** ~3–4h · **Depends on:** phases 07, 09

## Why
User (12-11): "3 ngày tới" always counts from today (opened 09/12 → 09–12/12; opened 11/12 → 11–14/12), so the page alone cannot
compare predictions across days. The signal log (`data/signals.csv`, from 11/12) already scores each day on its own window, but
only item pages show it, and it has no data yet. User wants it now, without waiting: where there is no yard result yet, show
what the world price did after the prediction.

## Idea
1. **Recompute past mornings** (before the log started) from data we already have: for each day D since the main item's first
   quote, the outlook the group page WOULD have shown at 06:30 — world move from the last quote BEFORE D to what was known before D
   (same `world_moves.move`, FX, suspect days; no look-ahead). Rows are labelled **"tính lại"**; days the bot logged are **"bot đã ghi"**.
2. **One row per situation**: consecutive days with the same base quote and the same outlook merge (same rule as `signal_log.episodes`).
3. **Score on the row's own window** (D → D+h, h = 3/5/7/10): the main item's last quote in that window vs the base price;
   ≥ 0,5% = up/down (same as `signal_log.outcome`). Up/lean-up right if the yard went up, down/lean-down if down, "đứng yên" if it held.
4. **No yard quote yet** → not scored; show **"Gợi ý: thế giới sau đó ±x% → đi tiếp cùng hướng / ngược hướng / đứng yên"**,
   clearly not a yard result. Window not over → "Chờ đến dd/mm".
5. Summary per group × horizon: right / scored for ≥ 2% signals, leans, "đứng yên"; the "không đổi" baseline on the same signal
   rows; "độ tin thấp" under 15 scored rows. Overview table for all groups.

## v4 (user 12-11: keep the 3/5/7/10 picker — "3 ngày có thể tăng nhưng 7 ngày chưa chắc cùng chiều") — CURRENT DESIGN
- **One row per yard quote.** For horizon N: the call shown on the morning **exactly N days before** that quote (whatever mốc was
  in force then — it can be an earlier stretch), and the yard move from the price in force that morning to the quote.
  No fallback: if that morning is before the first quote → "–". Each quote scored once per N; different N can disagree.
- Summary sentence for the chosen N + "So các mốc: 3 ngày 1/3 · 5 ngày 1/3 · 7 ngày 0/3 · 10 ngày 1/2" + ✓/✗ bar;
  overview table = all groups × all N (with the "giữ giá" guess next to each).
- Top row "Chưa báo lại" follows N too (user 12-11): "Nếu vựa báo giá ngày mai dd/mm → chấm dự kiến sáng (mai − N)" + "Dự kiến hôm nay sẽ được chấm nếu vựa báo giá ngày (hôm nay + N)".
- **v5 (user 12-11): "Hôm nay … các ngày tới" box at the top** of the section (follows the group picker; selected N highlighted):
  one row per 3/5/7/10 → end date, label, "chấm nếu vựa báo giá ngày …", "trước đây đúng a/b" for that N, and "ngắn hơn
  thời gian vựa thường đổi giá" when N < lag.min. **Vì sao** bullets: world move in VND (USD · tỷ giá), size (< 1% / 1–2% / ≥ 2%),
  usual lag, past same-direction count. Note: the direction is the same for every N (world known up to today only).
  Text comes from the existing `groups[].outlook` (no new numbers).
  Plus a **"Giá thế giới gần đây"** box: sparkline of the last ~10 sessions (`world_series[driver].points`, SHFE back-adjusted),
  dashed line + dot = the mốc session (last session before the yard's quote), chips "dd/mm price ±x% vs mốc" (source currency;
  grey < 1%); the VND total stays in the "Giá thế giới" reason line.
- **v6 (user 12-11): strength levels, one badge style each** (world move vs mốc, VND):
  ▲▲ Tăng rất mạnh (solid dark green, white text) · ▲ Tăng mạnh (≥ 2%, green tint + border) · ↗ Tăng nhẹ (1–2%, dashed green)
  · → Đứng yên (< 1%, grey) · ↘ Giảm nhẹ (dashed red) · ▼ Giảm mạnh (red tint) · ▼▼ Giảm rất mạnh (solid dark red) · ? Chưa đo được
  (dotted grey) · ⏱ có thể chưa kịp (amber, extra badge). 1% / 2% unchanged (signal log uses them). **"Rất mạnh" per group** =
  90th percentile of |10-session move| of its world series (stored history, ≥ 60 windows, else none): today Nhôm 8,1% ·
  Đồng 6,1% · Bình 2,8% · Sắt 3,0% · Nhớt 23,8% (230 windows from 01/2026). No legend (user 12-11: too busy); "Mức đổi" reason
  says the level and the group's line. Apply the same badges to the group report (outlook panel / table) when implementing.
  Later: the 2% line is almost always hit for Brent (87% of 10-session windows) — revisit with more Nhớt quotes.
- Waiting row also shows a dashed **"Gợi ý, chưa phải kết quả vựa"** box: world (VND) from the morning that would be scored to
  now, and whether it goes the same way as that call (flat if < 1%). Never counted in the score.
- Real data: Nhôm 3d 1/3, 5d 1/3, 7d 0/3, 10d 1/2; Bình 3/5, 3/5, 2/5, 1/5; Nhớt 0/3, 1/3, 0/3, 0/3 — the "giữ giá" guess is
  never better than the page here except Bình 3–5 days (2/5 vs 3/5). Few cases: first look only.

## v3 (superseded: no picker, scored the call on the quote morning)
- **Scored call = what the page said on the morning the yard quoted again** (last morning of the stretch). Question answered:
  "Lúc vựa báo giá lại, trang đang nói gì — có đúng chiều không?"
- **No 3/5/7/10 picker in this section**: the direction "so với mốc" is the same for every horizon (only "cần để ý" depends on it),
  and v2's "N ngày trước" silently fell back to the stretch's first morning when the yard quoted again sooner (stretches are 1–8 days).
- **One plain sentence instead of 3 stat boxes**: "Nhôm các loại: vựa đã báo giá lại 3 lần. Trang đoán đúng chiều 2 lần, sai 1 lần.
  (Nếu cứ đoán 'vựa giữ giá' thì đúng 0 lần.)" + a small ✓/✗ bar + "mới 3 lần — chưa đủ để tin (cần 15)".
- Real data: Nhôm 2/3 (giữ giá 0/3), Bình ắc quy 3/5 (1/5), Nhớt 1/3 (0/3); Đồng, Sắt: chưa có lần báo lại.
- Row wording: "✓ Đúng chiều", "✓ Đúng — vựa giữ giá", "✗ Sai chiều", "✗ Vựa vẫn đổi" (page said đứng yên), "✗ Vựa giữ giá" (page said a direction).
- This also answers open question 3: "đứng yên" calls are scored (right when the yard held its price).

## v2 changes (superseded by v3)
- **One row per yard-quote stretch** (mốc = a quote → the next quote). v1 scored one yard change several times (Nhôm 02–05/12:
  4 rows, 1 change) — removed.
- Each stretch is scored **once per horizon N**: the prediction shown on the morning **N days before** the next quote (the
  stretch's first morning if it is shorter). Every morning of the stretch is shown as a chip ("02/12 −0,1%"), the scored one outlined.
- Wording: "so với mốc" (cumulative since the quote, not vs yesterday) + a "Cách đọc" box with the 100 → 99 / 102 / 101 example;
  USD / tỷ giá split; "Vựa vẫn đổi" instead of "Sai" for a "đứng yên" prediction; world move from that morning to the quote.
- Real data v2 (3 days): Nhôm 0/3, Bình ắc quy 1/5, Nhớt 0/3; the "không đổi" guess equally bad (0/3, 1/5, 0/3) — the yard changed
  price almost every time, while 3 days before, the world move was still small. v1's "nghiêng 3/3" came from double counting.

## Mockup v1 findings (superseded — double counting)
- Nhôm: ≥ 2% 1/1, nghiêng 3/3, đứng yên **0/3** (the yard moved although the world was flat); 4 rows waiting.
- Bình ắc quy: ≥ 2% 1/2, nghiêng 2/2, đứng yên 0/2. Nhớt: ≥ 2% 0/1. Đồng, Sắt: no history yet (first quote 10/12).

## Limits (say so on the page)
- Recomputed rows use today's Sheet (a price typed in late is visible) and today's main item; the "cần để ý" (lag) bucket is not
  recomputed (the lag known at the time would need the evidence as of that day) → shown as the plain direction.
- Few rows (1–11 per group): the numbers are a first look, not proof (roadmap Phase 2 at ≥ 15).

## Implementation sketch (after approval)
- Python: `collector/scrapcast/history.py` — recompute + episodes + outcomes per group (reuse `world_moves`, `signal_log` rules);
  logged days come from `signals.csv`; `web_data` adds `groups[].history` (schema 3 → 4). Tests with hand-made series
  (no look-ahead, merge rule, each status, scoring, "world after" hint).
- Web: `components/prediction-history.tsx` (horizon + group pickers shared with the page state, stats, table, overview);
  text built in Python like phase 09.

## Open questions for the user (answered 12-11: 1 = under the group table, 2 = keep "tính lại", 3 = yes, "đứng yên" is scored)
1. Placement: under the group table (mockup), or a separate page `/lich-su/` in the menu?
2. Keep the recomputed rows (before 11/12) on the page, labelled "tính lại" (recommended — it is the only data we have now),
   or show only what the bot logged?
3. Should "đứng yên" predictions be scored (mockup: yes — they were wrong 0/3 for Nhôm, useful to know), or only ↑/↓ and leans?

## Implemented (12-11)
- `collector/scrapcast/history.py`: `mornings` (recompute + logged override; logged % kept, split dropped if the data changed),
  `score_rows` (exact N days before, no fallback), `summary`, `waiting` (+ world hint, never scored), `recent_world`.
- `group_data.py`: `strong_line`, `level`, `level_note`, `LEVEL_LABELS`; outlook gets `level`, `level_label`, `level_note`;
  lean `short` = "giảm nhẹ"; `config.STRONG_*`. `web_data.py`: schema 4, `groups[].history`.
- Web: `prediction-history.tsx`, `world-recent.tsx`, `LevelBadge` in `outlook-badge.tsx` (all outlook badges use levels),
  `--vup/--vdown` tokens, `site-data.ts` accepts schema 3 or 4 (history optional → section hidden on old data).
- Tests: `tests/test_history.py` (17), schema test → 4.
