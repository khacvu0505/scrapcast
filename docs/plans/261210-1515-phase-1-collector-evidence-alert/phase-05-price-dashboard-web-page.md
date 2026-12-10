# Phase 05 — Price dashboard web page

**Priority:** high (user's main way to follow prices; Telegram alert deferred) · **Status:** built locally 2026-12-10 (85 tests); goes online with phase 04 · **Effort:** ~3h

## Result (2026-12-10)
- `python -m scrapcast.cli site [--sheet-file x.csv]` → `site/index.html` (~235 KB, fully self-contained).
- Review: `reports/code-reviewer-261210-1625-phase-5-price-dashboard-review.md` — no XSS, no data leak, numbers verified. All findings fixed:
  Chart.js now **inlined** (`scrapcast/static/chart-4.4.1.umd.js`, MIT) instead of CDN → no blank page on slow network, works offline
  (jsDelivr forbids SRI on its auto-generated file); SHFE chart lines chained across contract rolls; overflow at 320 px / long names;
  signal from the rounded value; neutral badge below 2% + reason shown; "dữ liệu cũ" mark; only the skipped-row COUNT is public;
  latest world value also in VND when FX exists; empty-data message.
- Checked in headless Chrome: 375 / 320 px light, 1440 px dark, and with the network disabled (13 cards + 13 charts render).
- Deviation: no separate `data.json` (data is inlined so the page opens from disk). · **Depends on:** phases 01–02 (04 for daily auto-update)

## Context
- User 2026-12-10: "web sau khi build xong" — wants to follow prices on a web page; Telegram later.
- Data already produced: `data/world_prices.csv`, `data/fetch_log.csv`, yard prices from the Google Sheet, evidence from `evidence_report.build_all`.
- GitHub docs (checked 2026-12-10): Pages is free only for **public** repos; private repos need GitHub Pro; on Free plans the published site itself is always public.

## What the page shows (mobile first, Vietnamese)
1. **Header:** last update time, data freshness per source (green/amber/red from fetch_log: OK today / late / failed).
2. **One card per yard item** (Nhôm, Xingfa, Bố thắng, Đồng mô tơ, Đồng phế, Sắt, Bình Honda, Bình tải, Nhớt):
   - latest yard price + date;
   - world driver: latest value (VND when FX exists) and **% move since the item's last yard price** — the same number the deferred alert would use, shown passively; colour only when |move| ≥ 2%, with the plain hint "thế giới đã giảm/tăng X% → vựa có thể đổi giá" (no advice wording);
   - evidence: x/15 price changes, match rates (since previous quote / 14-day window), lag — with "chưa đủ dữ liệu" until 15.
3. **Chart per item:** yard price vs world driver over time, both indexed to 100 at the first yard date (so different units compare), driver + cross-checks as lines, yard as steps/dots.
4. **Footer:** sources + "không phải lời khuyên mua bán".

## Architecture
- `scrapcast/site_builder.py` → writes `site/index.html` + `site/data.json` (static, no server, no database).
- HTML/CSS/JS written by hand; Chart.js from a pinned CDN version; light/dark via `prefers-color-scheme`; numbers `tabular-nums`; works at 375 px.
- `python -m scrapcast.cli site` builds it; locally the user opens `site/index.html`.
- Phase 04 workflow runs `collect → report → site` daily and publishes `site/`.

## Hosting — DECIDED 2026-12-10: two repos
- Code + data stay in the **private** repo. The phase-04 workflow builds `site/index.html` and pushes ONLY that
  file to a small **public** repo with GitHub Pages on (free). Push auth: a fine-grained token limited to that one
  public repo (`SITE_DEPLOY_TOKEN` secret), created by the user.
- The page is self-contained (data inlined), so it also opens straight from disk on the Mac.

Options that were considered:
| Option | Cost | Repo | Site visibility | Setup |
|---|---|---|---|---|
| A. GitHub Pages, repo made **public** | free | public (code + data visible) | public URL | simplest, one platform |
| B. Cloudflare Pages | free | stays private | public URL (not listed anywhere) | needs a Cloudflare account, ~10 min |
| C. GitHub Pro + Pages | ~4 USD/month | private | public URL | upgrade account |
| D. No hosting: open `site/index.html` on the Mac | free | private | only this Mac | no phone access; updates only when the Mac runs `collect` |
Data on the page = world prices (public anyway) + yard prices (the Sheet is already public-by-link).

## Steps
1. `site_builder.py`: collect per-item card data (reuse `evidence_report`, `world_moves`) → `data.json`; tests on synthetic data.
2. HTML template (single file, inline CSS/JS) + chart; check contrast in both themes and 375 / 768 / 1440 px.
3. `cli.py site`; build from real data; screenshot check.
4. Hook into phase 04 workflow + chosen hosting.

## Todo
- [ ] card data + tests
- [ ] page template + charts
- [ ] `site` command, local check on phone width
- [ ] deploy with phase 04

## Success criteria
- On a phone, the user sees every item's latest yard price, the world move since then and the evidence status in one scroll; page updates daily without manual work (after phase 04).

## Risks
- Public URL: anyone with the link can see prices (same as the Sheet today).
- Chart CDN down → cards still readable (charts are extra).
