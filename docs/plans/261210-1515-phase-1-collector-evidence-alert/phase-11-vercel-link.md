# Phase 11 — Same web on Vercel (shorter link)

**Priority:** low · **Status:** LIVE 2026-12-11 at https://scrapcastcheck.vercel.app/ (project name typed "scrapcast_check", Vercel dropped the `_`); open check: bot commit 12/12 · **Effort:** ~10 min · **Depends on:** phase 06, 09

## Why
User wants an easier link than `khacvu0505.github.io/scrapcast/`. GitHub Pages keeps running (same repo, same data); Vercel is a
second host of the same static site. Changes the "Hosting: GitHub Pages" decision in HANDOFF → now **GitHub Pages + Vercel**.

## Facts checked 2026-12-11 (Vercel docs)
- Root Directory = `web`: "By default, your build can access files outside of that directory, and your commands can use `..`
  to move up a level" (vercel.com/docs/builds/configure-a-build) → `getSiteData()` can read `../data/site-data.json`.
  Only if the setting "Include files outside the root directory in the Build Step" is turned OFF it cannot.
- "Vercel for GitHub will deploy every push by default" (vercel.com/docs/git/vercel-for-github).
- NOT in the docs (verify after setup): Next.js `output: "export"` on Vercel (expected to work); whether the bot's daily data
  commit (pushed with `GITHUB_TOKEN`) triggers a Vercel deploy — the GITHUB_TOKEN "no new run" rule is about GitHub Actions
  workflows; Vercel listens to GitHub's push webhook (hypothesis).

## Code
None needed: `next.config.ts` only sets the `/scrapcast` base path when `PAGES_BASE_PATH` is set (GitHub workflow only),
so on Vercel the site runs at `/`. `robots: noindex` stays (not a public search result).

## Steps (user, on vercel.com)
1. Log in with GitHub → **Add New… → Project** → import `khacvu0505/scrapcast` (allow the Vercel GitHub app on this repo only).
2. Project name `scrapcast` (→ `scrapcast.vercel.app` if free; otherwise Vercel adds a suffix).
3. **Root Directory: `web`** · Framework: Next.js (auto) · leave Build/Output defaults · keep "Include files outside the root
   directory" ON · no environment variables.
4. Deploy → open the `*.vercel.app` link.

## Checks after setup (Claude can do, read-only)
- 2026-12-11 done: `/`, `/sources/`, `/item/nhom/`, `/item/nhot/` → 200; JS assets 200; chart renders (headless Chrome);
  data = committed `data/site-data.json` ("Cập nhật 2026-12-11 10:23"; GitHub Pages shows 10:30 because its push build regenerates the JSON).
- Home page shows "Báo cáo giá phế liệu — theo nhóm" with today's "Cập nhật", `/sources/`, `/item/nhom/` open.
- 12/12 after 06:30: Vercel Deployments list has a deploy for the bot commit "data: daily update 2026-12-12", and the page date changed.
  If not: add a deploy hook (Vercel → Settings → Git → Deploy Hooks) called from `daily.yml` after the data commit (needs a secret → plan).

## Risks
- Two links: if one stops updating, the "Cập nhật" date and the stale warning (`StaleNotice`, > 36 h) show it.
- Vercel Hobby is for non-commercial use; this is a personal tool.
