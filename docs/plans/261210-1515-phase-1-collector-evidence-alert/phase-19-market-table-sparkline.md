# Phase 19 — "Thị trường hôm nay": 2 numbers + a 10-session mini chart instead of 5 % columns

**Priority:** low–medium (readability) · **Status:** **done, pushed `175071f` 13/12** (user approved; mobile: keep the table scrolling sideways) · **Effort:** ~1–1,5h · **Depends on:** —
User 13/12: the 5 columns "so với 1/3/5/7/10 phiên trước" are confusing ("đỏ nhiều phiên = liên tục giảm?" — not necessarily:
Nhôm LME is red everywhere but fell on ONE day, 11/12; Nhôm SHFE fell steadily). Approved layout:

```
Giá thế giới  Dùng cho        Mới nhất              Phiên gần nhất  2 tuần   10 phiên gần nhất
Nhôm LME      Nhôm các loại   2.757 USD/t (11/12)   −1,7%           −2%      ▁▁▂▁▁▁▁▁▁█   (bars: red down / green up)
```

## Changes
1. **Python `web_data._market`**: add `daily` = the last 10 sessions, oldest first: `[{"day", "pct"}]`, each = that session vs the
   one before, same rule as `moves` (`world_moves.move`, VND incl. FX, SHFE chained; a gap → `pct: null`, never guessed).
   `moves` stays (other pages / older code). Schema stays 4 (optional field).
2. **Web `market-today.tsx`**: columns Giá thế giới · Dùng cho · Mới nhất · **Phiên gần nhất** (`moves["1"]`) · **2 tuần**
   (`moves["10"]`) · **10 phiên gần nhất** (new `Sparkline`: one bar per session, up = green above the middle line, down = red
   below, height ∝ |%|; scale per row = max(|%| of the row, 1%) so 0,1% wiggles stay small; `null` = a grey dot).
   Hover a bar (`<title>`): "11/12: −1,7%". Tap/click a row → a line under it with every day: "02/12 +0,3% · 03/12 −0,1% · …".
   The explanation line says: "Cột cuối: mỗi vạch = 1 phiên — nhiều vạch đỏ = giảm đều; 1 vạch đỏ dài = giảm mạnh 1 ngày."
   Older data without `daily` → the old 5 columns (fallback).
3. No auto text like "giảm đều" (could be wrong) — the bars show it.

## Tests
- Python: `daily` has 10 entries oldest→newest, % per session = (v_i / v_{i-1} − 1) in VND; a missing session → null; SHFE chained.
- Web: helper `sparkBars(daily)` (pure, in `lib/`): heights, colors, null handling, min scale. Lint, tsc, build, screenshot.

## Open question
- Mobile: the table already scrolls sideways; keep it, or drop "Dùng cho" on small screens? (proposed: keep, scroll)

## Progress 13/12
- Python `web_data._market`: `daily` (last 10 sessions, oldest first, VND, gap → null), `used_for` (main / check groups from config).
- Web `market-today.tsx` (client): Phiên gần nhất · 2 tuần · Sparkline (`lib/spark.sparkBars`, per-row scale ≥ 1%), click a row =
  every day's %. Older data → old 5 columns. Tests: Python 193, web 22 (+2); lint, tsc, build, screenshot ✓.
