---
title: ScrapCast phase 1 — world price collector, evidence report, seller alert
status: draft (waiting for user review)
created: 2026-12-10
blockedBy: []
blocks: []
---

# ScrapCast phase 1

Goal: while yard prices pile up in the Google Sheet, (1) store trustworthy world prices every day,
(2) measure automatically whether yard prices follow them, (3) send a seller alert on Telegram.
No web app, no database, no LLM in this phase.

## Decisions already made (user, 2026-12-10)
- Purpose: help the user decide **when to sell** scrap.
- Stack: Python script, runs daily on **GitHub Actions** (free).
- Location: `~/Documents/scrapcast` + private GitHub repo. **User** runs `git init`, creates the repo, adds secrets, commits and pushes. Claude never commits or pushes.
- Alerts: **Telegram** bot.
- Yard data: Google Sheet `1kRltuPsAz1sLB_X-tmnW70NtMHTkb5gpm7OIIIsBzLg` (tab gid 0). Only time, item, price matter; source is optional.

## Verified facts (2026-12-10)
- Westmetall LME Cu/Al/Pb (cash, 3-month, stock): works; table lists **2026 only** (02 Jan → today, 239 rows) → must store daily before the year ends.
- SHFE `kx{YYYYMMDD}.dat`: works, also for 2025 dates → full backfill possible. Contract rolls (al 2701 → 2702 on 03/12).
- Vietcombank XML USD/CNY sell: works.
- FRED `DCOILBRENTEU` (official EIA Brent spot): works, 1–2 day lag. Yahoo `BZ=F` disagrees (87–91 vs 95–101) → FRED is primary.
- Sheet is readable without login via CSV export; prices come as `"10,5"` (comma decimal).
- LME cash has ±8% one-day squeezes → signals use **3-month**.

## Phases
| # | Phase | Effort | Status |
|---|---|---|---|
| 1 | [Project setup + world price collectors](phase-01-project-setup-and-world-price-collectors.md) | ~3h | done 2026-12-10 |
| 2 | [Yard Sheet reader + evidence report](phase-02-yard-sheet-reader-and-evidence-report.md) | ~2h | done 2026-12-10 |
| 3 | [Telegram seller alert](phase-03-telegram-seller-alert.md) | ~1h | **deferred** (user 2026-12-10: watches prices on the web first; build later) |
| 4 | [GitHub Actions schedule + 2026 backfill](phase-04-github-actions-schedule-and-backfill.md) | ~1h | **GitHub part deferred** (user 2026-12-10: keep it local, will set up GitHub himself later; repo choice still open: 1 public repo suggested). Local daily run: `sh run-daily.sh`. Must run `collect` at least once between 28–31/12 to keep Dec LME rows |
| 5 | [Price dashboard web page](phase-05-price-dashboard-web-page.md) | ~3h | LIVE 2026-12-10 at khacvu0505.github.io/scrapcast (1 public repo, GitHub Pages) |
| 6 | [Next.js web app (customisable UI)](phase-06-nextjs-web-app.md) | ~4–6h | built locally 2026-12-10 (no DB, GH Pages, Chart.js); review running; waiting user push |
| 7 | [Signal log + 3/5/7/10-day scoring + market block](phase-07-signal-log-and-short-horizons.md) | ~3h | draft, waiting for review |
| 8 | [Backfill SHFE 2026 + FX history](phase-08-backfill-shfe-and-fx-history.md) | ~2h | done + pushed `bc5c6e6` 2026-12-10 |
| 9 | [Group report page (outlook 3/5/7/10 days by group)](phase-09-group-report-ui.md) · [mockup](phase-09-mockup.html) | ~5–6h | done + pushed `f0d1340` 2026-12-11 (deploy ✓) |
| 10 | [Store Yahoo Brent BZ=F daily, data only (O8)](phase-10-store-yahoo-brent.md) | ~1h | code done 2026-12-11 (109 tests); user runs backfill + pushes |
| 11 | [Same web on Vercel (shorter link)](phase-11-vercel-link.md) | ~10 min | 2026-12-11: no code; user sets up on vercel.com |
| 12 | [Zoom / pan on the group chart](phase-12-chart-zoom-pan.md) | ~2h | code done 2026-12-11; user tests on a phone + pushes |

## Item → world driver
| Yard item | Driver (VND/kg) | Cross-check |
|---|---|---|
| Nhôm, Xingfa, Đà xô, Đà trắng, Máy xô, Máy lốc dầu, Bố thắng xe máy | LME_AL_3M | SHFE_AL, COMEX_ALI |
| Đồng mô tơ, Đồng phế | LME_CU_3M | SHFE_CU, COMEX_HG |
| Sắt | SHFE_RB | SHFE_HC |
| Bình Honda, Bình tải | LME_PB_3M | — |
| Nhớt (per litre) | BRENT_FRED | — |

## Early observations — NOT conclusions, re-check when each item has ≥ 15 price changes
Logged 2026-12-10 from 30 yard prices (30/10–10/12). User decision: just note them, compare again later.
| # | Observation | n | Re-check |
|---|---|---|---|
| O1 | Nhôm: since-previous-quote LME 1/3, COMEX 2/3; 14-day window LME 2/3. SHFE_AL not measured yet | 3 changes | after SHFE backfill + ≥15 changes; maybe switch driver |
| O2 | Bố thắng xe máy moved with aluminium (1/1) | 1 | ≥15 changes |
| O3 | Bình Honda / Bình tải vs LME lead: 1/4 (both views); yard moves in ~1–1.4% steps, near the 0.5% noise floor | 4 | ≥15 changes; maybe raise noise floor for batteries |
| O4 | Nhớt vs Brent: 0/2 since previous quote but 2/2 on the 14-day window (yard +9.5% over a month while Brent −13.3%) | 2 | ≥15 changes; maybe other driver or no forecast |
| O5 | Lag (14-day window, matched only): Nhôm 10–13 days on falls, Bố thắng 10, Bình 3, Nhớt 4–12 | 2–3 each | ≥15 changes; windows overlap → optimistic |
| O6 | Pass-through ratio 10/12: đồng mô tơ ≈ 99% LME Cu, đồng phế ≈ 91%, bình ≈ 45% lead, sắt ≈ 66% SHFE rebar | 1 day | needs FX history to track over time |
| O7 | Yard source is ignored (user choice). Two yards quoting different levels can look like a price change | design risk | if evidence looks noisy, tag the source again |
| O8 | Brent (Nhớt driver) has no cross-check series, so a bad Brent day can never be flagged; the 10/12 Nhớt signal (+2.25%) comes mostly from one +6.5% day (12-07→12-08) | 1 | add Yahoo BZ=F as a returns-only cross-check (its level differs ~10% but daily moves can confirm). 2026-12-11: 08/12 = EIA source (not revised); FRED vs Yahoo same direction 56/68 days, FRED sd 4.64% vs 2.81%, 13 days > 3 pt apart → phase 10 stores BZ=F (data only) |
Source: `reports/evidence.md` (regenerated by `python -m scrapcast.cli report`).

## Resolved questions (user, 2026-12-10 15:36)
1. Storage: **CSV files in the repo**, committed daily by the GitHub Action bot (option a). No Google service account.
2. Alert threshold: **2%** world move (in VND, so FX is included) since the item's last yard price; one alert per item per direction until a new yard price; tuned per item later from the evidence report.
3. Alert time: **06:30** Vietnam time daily.
4. Sheet stays public-by-link; read via CSV export, no credentials.
