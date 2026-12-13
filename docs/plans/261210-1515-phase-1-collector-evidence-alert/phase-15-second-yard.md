# Phase 15 — Second yard (Phế liệu Hoàng Huân) kept apart from our yard

**Priority:** medium · **Status:** **done + pushed `7e06ed2`** 2026-12-11; 20 Sheet rows added (rows 34–53, 28/11 → 10/12) · **Effort:** ~1–2h

## Why
User joined Hoàng Huân's price group (history from early 12/2026). Their prices are ~1 below our yard on every matching item
(10/12: Xingfa 68–69 vs 70, Bố 41 vs 42, bình lớn/nhỏ 20/21 vs 21/22; "giá hơn số lượng đầu tấn"). Today the Sheet reader ignores
"Nguồn": two yards on different days look like a price change (O7), same day → median. Mixing would create fake moves.

## Decisions (user 12-11)
- Map: Xingfa 68–69 → **Xingfa + sàn cont 68,5**; Bố → **Bố thắng xe máy**; "Lớn nhỏ: 20-21" → **Bình tải 20, Bình Honda 21**.
  Skip Máy (49–55, "sắt trừ theo thực tế"), Đà sạch, and items we do not track (Bếp, Mon, Đà dơ, cốt pha, Dzin, XN chuẩn, Lá báo,
  Niềng, Đà lô, Chì, Kẽm).
- A range → the **midpoint**; the original text goes to "Tin gốc".
- Nguồn = "Phế liệu Hoàng Huân".

## Change
1. `config.SEPARATE_SOURCES` (Sheet "Nguồn", case/accents-normalised → short label). Rows from these sources are **not** in the main
   yard series → every current number, signal and score stays the same.
2. `yard_sheet_reader`: `YardPrice.source`; `daily_series` skips separate sources; `other_series` = label → item → [(day, price)].
3. `web_data`: per item `others` = [{source, last_day, last_price, prev_day, prev_price, change_pct (vs ITS OWN previous)}];
   group item rows carry it too. Schema stays 4 (optional field).
4. Web: "Hoàng Huân: 68,5 (10/12)" next to our yard price (group table item rows, item page).
5. **Never** (user 12-11): Hoàng Huân is reference only — the user is in that group temporarily and may be removed at any time.
   No scoring / evidence on it, nothing that depends on it continuing. Measured 12-11 anyway: its Xingfa flips ±1 (range rounding).

## Order
Code → tests → user pushes → **then** Claude appends the rows (an old-code bot run would mix the yards).
