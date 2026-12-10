# Phase 06 — Next.js web app (customisable UI)

**Priority:** medium · **Status:** draft, waiting for user review · **Effort:** ~4–6h · **Depends on:** phases 01, 02, 05 (live)

## Context
- User 2026-12-10 17:22: wants a real web codebase to customise freely, in their usual stack (Next.js / React / TypeScript).
- Selected feature: **free UI/code changes** only. NOT selected: price-entry form, settings UI, login.
- Stack choice: Next.js + Vercel + Postgres. Because nothing needs to be SAVED from the browser yet, the plan starts
  **without a database** (YAGNI) and keeps the path open to add Postgres when forms/settings/login are wanted.
- Today: Python pipeline (tested, 85 tests) runs daily on GitHub Actions and publishes a static page.

## Architecture
```
GitHub Actions 06:30 ─ Python: collect → report → site-data.json ─► commit data/site-data.json
                                                                        │ (push to main)
                                         Next.js app (web/) builds ◄────┘ reads data/site-data.json at build time
                                         → static export → hosting (see open question 2)
```
- **Data contract:** Python writes `data/site-data.json` (same object `site_data.build()` already makes, plus a
  `schema_version`). Next.js imports it at build time → fully static, fast, no server, no secrets.
- Python keeps doing all numbers (moves, signals, evidence). The web app only displays → one source of truth,
  numbers stay tested.
- `web/` folder in the same repo: Next.js (App Router, TypeScript), Tailwind CSS with the light/dark tokens from the
  original prompt, Chart.js via react-chartjs-2 (same charts as today) — user can swap libraries freely.
- Pages: `/` overview (cards, same as today), `/item/[slug]` detail (bigger chart + full evidence table),
  `/sources` (data health). Responsive: sidebar ≥1024 px, bottom nav <1024 px (as in the original prompt).

## Later (not in this phase): when the web must SAVE things
- Postgres (Neon or Supabase free) + Prisma; admin login (jose cookie, env credentials); price-entry form replacing
  the Sheet; settings UI. Needs a server → Vercel. The Python collector would then write into Postgres.

## Steps
1. Python: `site` command also writes `data/site-data.json`; workflow commits it. Tests.
2. Scaffold `web/` (Next.js + TS + Tailwind), typed `SiteData` matching the JSON, tokens + theme toggle.
3. Port cards, charts, sources chips to components; add item detail + sources pages.
4. Static export build; deploy per open question 2; check 375 / 768 / 1440 px light + dark.
5. Hand-over: files list + commit message + commands for the user.

## Todo
- [ ] site-data.json contract + test
- [ ] Next.js scaffold + tokens
- [ ] components + 3 pages
- [ ] deploy + responsive check
- [ ] hand-over

## Success criteria
- Same numbers as today's page; user can change UI in React/TS and see it after a push; page updates daily automatically.

## Risks
- Two front-ends during migration → retire the Python HTML template once the Next.js page is live.
- Vercel free tier is for personal, non-commercial use (fits this project).

## Decisions (user, 2026-12-10 17:3x)
1. **No database.** Yard prices keep coming from the Google Sheet (entered daily or every few days);
   world-price history = `data/world_prices.csv` in git. Postgres only if forms/settings/login are wanted later.
2. Hosting: **GitHub Pages** (proposed, already live) — confirm before deploy.
3. Charts: **Chart.js** (proposed) + a range picker (1 tháng / 3 tháng / cả năm) and a full price table on item pages.
