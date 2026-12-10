# Phase 04 — GitHub Actions schedule + 2026 backfill

**Priority:** high (Westmetall only shows the current year) · **Status:** GitHub files prepared 2026-12-10, waiting for user push · **Effort:** ~1h · **Depends on:** phases 01, 02, 05

## Decisions 2026-12-10 (user) — replace the 2-repo design
- **1 PUBLIC repo** on the user's **personal** GitHub account; Pages served from the same repo via `actions/deploy-pages`.
- `plans/` and `site/` are git-ignored (plans stay on this Mac; site is built by the Action).
- Local `git init -b main` done with repo-local identity `Vu Nguyen <khacvu0505@gmail.com>` (global work identity untouched). Nothing staged/committed by Claude.
- Prepared: `.github/workflows/daily.yml` (cron 23:30 UTC, tests → collect → report → site → bot commits data/ + reports/ → Pages), `README.md`, `.gitignore`. 46 files scanned: no emails, tokens or local paths.
- **Prerequisite before the first push:** Google Sheet link sharing must be "Viewer" (it was "anyone with link = Editor" on 12-10, and its ID is in `config.py`).
- `gh` CLI is not installed → user creates the repo on github.com.
- Not done yet: historical backfill (SHFE 2026 + FX history source) — separate step.

## Requirements
- `.github/workflows/daily.yml`: `cron: '30 23 * * *'` (06:30 Vietnam) + manual `workflow_dispatch`.
- Steps: checkout → Python 3.12 → `pip install -r requirements.txt` → `collect` → `report` → save data.
  (`alert` step added later, when phase 03 is resumed.)
- Saving data depends on open question 1:
  - (a) **recommended:** the workflow commits `data/*.csv` + `reports/evidence.md` with the bot identity (`permissions: contents: write`). This is the user's own automation, set up by the user.
  - (b) write to a 2nd Sheet tab via a Google service account secret.
- **Backfill (run once, locally or via `workflow_dispatch`):** `cli.py backfill --from 2026-01-02` — Westmetall full 2026 table, SHFE daily files (≈1 request per trading day, 1 s pause), FRED full series, Vietcombank has only today → FX history from FRED `DEXVNUS`? **not verified** → fallback: Yahoo `VND=X` / `CNY=X` flagged `isFallback`.
- Must run before **31/12/2026**.

## Hand-over (user does these; Claude prepares exact commands)
1. `cd ~/Documents/scrapcast && git init` → first commit (files list + message prepared by Claude).
2. Create private GitHub repo, push.
3. Add secrets `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`.
4. Run the workflow once by hand; check Telegram + `reports/evidence.md`.

## Todo
- [ ] workflow file
- [ ] backfill command + historical FX source verified
- [ ] hand-over commands written
- [ ] first manual run checked

## Success criteria
- Scheduled run succeeds 3 days in a row; `data/world_prices.csv` grows daily; fetch_log has no silent gaps.

## Risks
- GitHub disables schedules in repos with no activity for 60 days → the daily data commit (option a) keeps it active.
- Free-tier minutes: ~1 min/run, far below the limit.
