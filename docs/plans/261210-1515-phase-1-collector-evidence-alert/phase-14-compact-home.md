# Phase 14 — Compact home page: one overview, one detail box (no repeats)

**Priority:** medium · **Status:** **code done 2026-12-11** (not committed) — mockup v7 approved (`phase-14-mockup-layout.html`) · **Effort:** ~1h · **Depends on:** 09, 13

## Why
User (12-11): the "DỰ KIẾN" panel (phase 09) and the "Hôm nay … — [nhóm]" box (phase 13) repeat the same facts
(badge, world move, lag, "cùng chiều x/y").

## Change (web only — no Python, no data change)
1. **DỰ KIẾN panel**: one row per group (name · level badge · world move + "theo VND" split, or the quiet reason ·
   "đúng a/b · chi tiết ›"), still split into "⏱ CẦN ĐỂ Ý" and "→ CHƯA CÓ GÌ". Drop the per-card details
   (Vựa thường đổi sau / Lần trước / Độ tin).
2. Clicking a row selects the group (shared state, the chart follows too) and shows the **detail box** right below inside
   the panel: 3/5/7/10 rows, recent world chart, reasons (+ "Độ tin" moved here), link "các lần trước ↓".
3. **"Dự kiến các lần trước — đã đúng chưa?"** stays at the bottom, **without its own pickers**: it follows the panel's
   horizon and group ("đang chọn: 3 ngày · Nhôm các loại").
4. Schema 3 data (no history): rows without "đúng a/b", no detail box (unchanged fallback).

## Files
- `web/src/components/outlook-panel.tsx` (rewrite: rows + detail), new `web/src/components/group-detail.tsx`
  (moved from `prediction-history.tsx` `Today`), `prediction-history.tsx` (no pickers / Today), `group-report.tsx` (props).

## Check
`npm test`, `npm run lint`, `next build` on committed data; click through on dev server (all groups, 3/5/7/10, light/dark, 500px).
