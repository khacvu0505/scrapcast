# Phase 5 review — price dashboard page

Scope: scrapcast/site_data.py, site_builder.py, site_template.html, cli.py#cmd_site, tests/test_site_*.py.
Probes: in-process build (now = 2026-12-10 09:00 UTC) + headless Chromium (playwright-core) on scratch copies; no project files edited, no `collect` run.

## Verified OK
- **XSS**: item names `<img onerror>`, `</script><script>…<!--<script>`, and an `<svg onload>` skipped row → no script ran, no element injected (`window.__pwn` undefined, 0 img/svg). JSON `<`/`>`/`&` escaping holds; template uses only `textContent`/`setAttribute`; lookup tables are keyed by config data, not Sheet text.
- **No secrets/paths**: payload has no fetch_log `detail`, no URLs, no file paths, no Sheet ID.
- **Numbers**: generated data = shipped site/index.html (all 13 cards equal). Nhôm −1.09% = LME_AL_3M 2811 (12-09) / 2842 (12-04) − 1 ✓. Nhớt +2.25% = Brent 101.36 (12-08) / 99.13 (11-30) − 1 ✓. `fx_included=False` is correct (the VCB series only has 12-10).
- "Today" = VN date; world data cut strictly before today; Chart.js blocked (abort) → 13 cards + "Không tải được biểu đồ"; 80 tests pass.

## Findings (ranked)

1. **Medium-High — a slow CDN blanks the whole page.** site_template.html:61-62. The Chart.js tag blocks parsing, and every card is built by the inline script after it. Probe: jsDelivr request left hanging → **0 cards, empty footer after 5 s** (an aborted request is fine). This breaks the spec risk line "Chart CDN down → cards still readable". Fix: render cards first, then load Chart.js later (`defer`, or inject a script and draw the queued canvases in `onload`; on `onerror`, show the fallback message). Also add `integrity`/`crossorigin` (SRI) since the page is public.

2. **Medium — the chart shows an SHFE contract roll as a price move.** site_data.py:37 indexes raw `p.value` across contracts. Probe: SHFE_RB flat in 2705, roll to 2710 (+3% level) on 12-15 → card `pct 0.0` (correct, chained) but chart `100 → 103` on 12-15. Card and chart disagree for Sắt (and SHFE cross-lines on Nhôm/Đồng). Fix: build the SHFE line from chained returns (cumulative `p.value/p.prev`), or drop/break the line at a contract change.

3. **Low — a long Sheet item name breaks the mobile layout.** template:35 (`.card h2` has no `overflow-wrap`). An unspaced 70-char name → page `scrollWidth 670` at 375 px. Fix: `overflow-wrap: anywhere` on `.card h2`.

4. **Low — 320 px viewport overflows.** template:33 `minmax(320px,1fr)` + 16px padding → `scrollWidth 336` at 320 px. Fix: `minmax(min(320px,100%),1fr)`.

5. **Low — rounding gives "2%" with no signal.** site_data.py:54-56: signal uses the raw pct, the payload uses the rounded one. Probe: −1.996% → `pct -2.0, signal 0` → amber "↓ 2%" with no hint, while the hint text says "≥ 2%". Fix: compute the signal from the rounded value, or show 2 decimals near the threshold.

6. **Low — "not measurable yet" shows as a measured 0%.** template:98-110. A price posted today returns `pct 0.0` with reason "không có phiên giao dịch nào ở giữa", but the reason is shown only when pct is null. 6 of 13 live cards show "→ 0% từ 10/12" in amber, which reads as "world flat". Fix: when pct==0 with a reason, show the reason (e.g. "chưa có phiên mới"). Unknown and 0% also use the same amber badge (spec: colour only when ≥ 2%).

7. **Low — the move can use world data up to 5 days old with no mark on the card.** world_moves MAX_STALE_DAYS via site_data.py:52. Chips are based on fetch `run_at`, not the data date: a source that keeps returning `OK added=0` stays "fresh". The `latest (dd/mm)` line is the only clue. Fix (optional): mark the card when `latest.day` is older than 1 weekday before today.

8. **Low — leftovers.** `skipped_rows` puts the full raw Sheet values into the public JSON but only the count is shown (send the count only). `latest` is in USD/CNY, but the spec says "VND when FX exists". Empty `items` renders a blank grid with no message.

Informational (already-reviewed module): the Nhớt signal (+2.25%) comes mostly from one +6.5% Brent day (12-07 95.19 → 12-08 101.36). Brent has no cross-check series, so `suspect_days` can never flag it.

**Status:** DONE_WITH_CONCERNS
**Summary:** No XSS or data leak found; the numbers match the CSV. Fix #1 (blank page when the CDN hangs) before going public; #2 gives misleading SHFE charts after a roll.
**Unresolved:** Is jsDelivr reliably reachable from VN mobile networks? Not verified.
