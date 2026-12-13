# Phase 12 — Zoom and pan on the group chart

**Priority:** low–medium · **Status:** code done 2026-12-11 — waiting for user test on a real phone + push · **Effort:** ~1.5–2h · **Depends on:** phase 09

## Why
User (12-11): the chart should zoom with the scroll wheel and pan by dragging, like other charts. Today only the period buttons
(7 / 14 / 30 days, 3 months, since 1 Jan) change the visible range.

## Library (checked 2026-12-11, `npm view`)
- `chartjs-plugin-zoom` **3.0.2** (official chartjs org, MIT, released 2026-11-23). Peer `chart.js >=3.2.0` (we have 4.6.3).
  v3 has **no dependencies** — "Gesture recognition uses the browser's native Pointer Events" (README). v2.2.0 needed hammerjs.
- Pin the exact version `3.0.2` in `package.json` (no `^`), install with `npm install chartjs-plugin-zoom@3.0.2 --save-exact`.
- Read the v3 option names from the installed package (types/docs) before coding — v3 is new; do not rely on v2 memory.

## Design (proposed)
1. **Zoom only along time (x)**; the y axis re-fits to what is visible (keeps the ±4% minimum, so a small move never looks like a crash).
2. **Desktop:** drag = pan left/right. **Ctrl/⌘ + wheel** = zoom. Plain wheel keeps scrolling the PAGE (the chart is mid-page;
   a plain-wheel zoom would trap the scroll). Mac trackpad pinch sends Ctrl+wheel, so pinch-zoom works on a Mac too.
3. **Phone:** two-finger pinch = zoom; one-finger drag = pan left/right only, vertical swipe still scrolls the page.
4. **Limits:** inside the chosen period + the days-ahead zone; at least 7 days visible.
5. **"Đặt lại"** button (shown only when zoomed) + one hint line: "Kéo để xem trước/sau · Ctrl/⌘ + cuộn (điện thoại: chụm 2 ngón) để phóng to".
   Switching group / period / horizon / theme already rebuilds the chart (`key`) → zoom resets.
6. Custom drawings (bands, dashed box, labels, future zone) use pixel positions → they follow the zoom; **clip them to the
   chart area** so they do not spill outside when zoomed.
7. Python / data unchanged (display only).

## Steps
1. Install the plugin (exact version); read its v3 options.
2. `group-chart.tsx`: register the plugin (client only), options per the design, y re-fit on zoom/pan, clip custom drawings, reset button + hint.
3. Helper for the visible y range in `lib/group-view.ts` (reuse `yRange`) + a test.
4. `npm test`, `npm run lint`, `PAGES_BASE_PATH=/scrapcast next build`; screenshots; user tries it in `npm run dev` (desktop + phone).
5. Update HANDOFF; hand over commit commands. Push → GitHub Pages + Vercel both rebuild.

## Risks
- New major version (3.x) is ~3 weeks old: if it misbehaves, fall back to 2.2.0 (+ hammerjs) or drop the feature.
- Phone gestures can fight page scrolling; test on a real phone before pushing.
- Bundle: + one small plugin, on the home page only.

## Answered (user 2026-12-11)
1. Wheel: **plain scroll zooms** the chart ("cuộn thường … tương tự các chart khác") → design point 2 changes: no Ctrl/⌘ needed.
   Trade-off accepted: scrolling the page with the mouse over the chart zooms it instead (move the pointer off the chart to scroll).
2. Scope: not answered → recommended default: **home group chart only**; item charts later.

## Done 2026-12-11
- `chartjs-plugin-zoom` 3.0.2 pinned (`--save-exact`, 0 vulnerabilities). Options read from the installed `index.d.ts`.
- `group-chart.tsx`: x-only zoom/pan, plain wheel zooms; when NOT zoomed, wheel-down (zoom out) is passed to the page so
  scrolling past the chart is not trapped (`onZoomStart` returns false); limits = period + days ahead, min 7 days; y re-fits to the
  visible part (`visibleYRange`, suggested bounds); custom drawings clipped to the chart area; "Đặt lại" + hint line;
  `data`/`options` built once per chart (a React re-render must not undo the zoom).
- x-only → the plugin sets `touch-action: pan-y` on the canvas → a vertical finger swipe still scrolls the page (read in its source).
- Checks: web test 15, tsc + lint clean, build OK. Headless Chrome driven over CDP (`scratchpad/zoomtest.mjs`): wheel zoom → "Đặt lại"
  shown; drag pans; "Đặt lại" resets; group switch resets; wheel-down when not zoomed scrolls the page (scrollY 702 → 1002); 0 JS errors.
- NOT tested: real phone (pinch, one-finger pan vs page scroll), real Mac trackpad.
