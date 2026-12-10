# Phase 6 review: Next.js web app (static export)

**Status:** DONE_WITH_CONCERNS
**Summary:** The app builds, renders and hydrates cleanly, and Sheet text cannot inject script (proven). Two problems need fixing before relying on it: the push trigger makes the daily job fail on `git push`, and the chart computes world moves differently from the evidence table.

## Checks run
- `npm test` 6/6, `npm run lint` clean, `PAGES_BASE_PATH=/scrapcast next build` OK (13 item pages), `pytest` 89 passed.
- **Browser probe** (Chromium, served `web/out`): 320 / 375 / 1440 px × light / dark on `/`, `/item/nhom/`, `/item/dong-phe/`, `/sources/`.
  - No console errors and no hydration warnings.
  - No horizontal overflow and no clipped tables.
  - No tap target under 24 px.
  - The canvas has `role=img` and an aria-label.
- **Theme:** with `localStorage.theme=dark` on a light OS, `<html>` has the `dark` class at first commit, so there is no flash. The toggle then reads "Tối".
- **Links and 404:** links include the basePath (`/scrapcast/`, `/scrapcast/sources/`). An unknown slug returns 404.
- **XSS probe:** a scratch build with item name `</script><script>…</script><img onerror>` and a `reason` field containing HTML.
  - The HTML has it escaped, and the RSC payload has it as `<` escapes.
  - Nothing ran on a hard load or on client navigation.
  - The only `dangerouslySetInnerHTML` is the fixed theme script (`layout.tsx:25`).
- **Item not in config:** a scratch build with an item whose `driver` is null builds and renders.
- **/item/nhom/ spot check:**
  - The page shows 53 on 05/12, "↓ 1,1%" and the first interval -5,5% / -1,6% / ✔. These match the JSON (`last_price` 53, `pct` -1.1, `change_pct` -5.45, `world_pct` -1.55).
  - On the chart (3m), LME at 12-09 = 98.80, which is 2811/2845 ✔.

## Findings (ranked)

### 1. Medium-High: the push trigger makes `git push` fail, so there is no deploy and the collected data is lost
- **Where:** `.github/workflows/daily.yml:9-11` (push trigger) together with lines 48-58 (commit + `git push`) and 19-21 (concurrency).
- **Scenario A:** you push a UI change, and run 1 starts `collect`. You push a fix a minute later. Run 1 reaches `git push`, but remote main has moved, so the push is rejected (non-fast-forward). The job fails, nothing is deployed, and run 1's collected data is thrown away.
- **Scenario B:** a push-run is in progress at 23:30 UTC, so the scheduled run waits behind it (`cancel-in-progress: false`). The waiting run's `GITHUB_SHA` was fixed when it was triggered. The push-run then pushes its data commit. The scheduled run checks out the stale SHA and its `git push` is rejected, so that day's scheduled update fails.
- **Side effect:** every code push also runs `collect` against the sources in the middle of the day.
- **Fix:**
  - Gate `Collect` and `Save data` with `if: github.event_name != 'push'`. A push only needs `report` + `site` + build.
  - Before the push, run `git pull --rebase origin main`. The data-only commit rebases cleanly.

### 2. Medium: the chart and the evidence table measure world moves from different days
- **Where:** `web/src/lib/chart-index.ts:50` (`d <= baseDay`), compared with `scrapcast/world_moves.py:136-137` (`last_index_before`, strictly before the day) and the page footer "Chỉ dùng giá thế giới có trước ngày vựa báo giá".
- **Proof:** on /item/nhom/, the table says LME moved **-1.55%** from 19/11 to 27/11 (close of 11-18 to close of 11-26). The chart puts LME = 100 on the 11-19 close and shows 99.67 on 11-27, a **-0.33%** move. The same interval shows two different world moves.
- **Why it matters:** the 11-19 LME close is published after the yard quoted that morning. So the chart's "100" uses information the yard could not have had, which is the bias the evidence rule exists to avoid.
- **Fix:** index world series to the last point **strictly before** `baseDay` when `baseDay` is a yard day. A cleaner option is to plot world points one day later ("known on"). Add a test that pins the 11-19 → 11-27 example.

### 3. Medium: npm code runs in a job that holds a repo-write token and OIDC
- **Where:** `daily.yml:14-17` (workflow-level `contents/pages/id-token: write`) together with lines 66-74 (`npm ci`, lint, build in the same job).
- **Scenario:** `actions/checkout` keeps the GITHUB_TOKEN in `.git/config` (`persist-credentials` defaults to true). A compromised transitive dev dependency's install script can read the token and push to `web/**`, which goes live on the next run. It can also mint an OIDC token, because `id-token: write` is granted to the build job.
- **Fix:**
  - Give each job its own permissions: build gets `contents: write` only; deploy gets `pages: write` and `id-token: write`.
  - Use `persist-credentials: false` on checkout and pass the token only in the save step.
  - Better still, move the Node build into a separate job with `contents: read`.

### 4. Low-Medium: zero items breaks the build, so the empty state can never show (proven)
- **Where:** `web/src/app/item/[slug]/page.tsx:15-17`.
- **Proof:** a scratch build with `items: []` fails with: Error: Page "/item/[slug]" returned an empty array from "generateStaticParams()". With "output: export", at least one route must be generated.
- **Effect:** the "Chưa có dữ liệu giá vựa." branch in `page.tsx:22` can never render. Every Sheet row being skipped, or an empty Sheet, means no deploy.
- **Fix:** when there are no items, return a placeholder param, e.g. `[{ slug: "_" }]`. `notFound()` already handles it. I have not verified that it builds to a 404 file.

### 5. Low-Medium, latent (from about 2027-12-04): the "Tất cả" range stops drawing world lines
- **Where:** `scrapcast/web_data.py:21,33` (`HISTORY_DAYS = 400` cutoff) together with `chart-index.ts:37,50` (no data on or before the base means the line is not drawn).
- **Scenario:** the Nhớt yard history starts 2026-10-30. Once `today - 400 days` passes that date (from 2027-12-04), BRENT's first stored point comes after the base day. The "Tất cả" chart then shows only the yard line. Other items hit the same thing about 400 days after their first quote.
- **Fix:** `since = min(today - 400, earliest yard day - CHART_LEAD_DAYS)`.

### 6. Low: the x axis does not match the selected range, and tick dates are up to a day off (screenshot)
- **Where:** `price-chart.tsx:78-79` (linear axis, no `min` / `max`, default "nice" ms ticks).
- **Proof:**
  - `/item/sat/` with "1 tháng" shows only 06/12–10/12.
  - The 12-07 point sits on the "06/12" label, and the 12-10 yard dot sits left of the "10/12" label.
  - On /item/nhom/ (3m), the axis runs from 29/08 to 23/12, which is past today.
- **Fix:** set `min: ts(start)` (except for "all") and `max: ts(today)`. Build the ticks on UTC midnights in `afterBuildTicks`, or use `stepSize` as a multiple of 86_400_000.

### 7. Low: a typo'd future date looks current
- **Where:** `item-card.tsx:21` and `item/[slug]/page.tsx:41` use `dm()`, which drops the year. `yard_sheet_reader._day` accepts any future date.
- **Scenario:** a row typed as "10/12/2027" becomes `last_price` and shows as "ngày 10/12". The chart axis also stretches a year ahead.
- **Fix:** in Python, send `day > today` rows to `problems`.

### 8. Low: freshness chips never go stale on screen
- **Where:** `source-chips.tsx` and `sources/page.tsx` show the `state` computed at build time.
- **Scenario:** if the daily job stops deploying, the site keeps showing green "Mới" chips indefinitely. Only "Cập nhật: …" shows how old the data is.
- **Fix:** add a small client check that flags the page when `generated_at` is more than 36 h old.

### 9. Low: `rangeStart` month overflow
- **Where:** `chart-index.ts:20-22`.
- **Examples:** "1m" from 2026-03-31 gives 2026-03-03 (28 days), and "6m" from 2026-08-31 also gives 03-03.
- **Fix:** clamp to the last day of the target month.

## Not issues (checked)
- **Hydration:** the chart renders only after hydration (server snapshot "server").
- **Theme:** the toggle uses a server snapshot of "system", and `suppressHydrationWarning` is only on `<html>`.
- **Slugs:** collisions get `-2` and stay unique. Slugs are always `[a-z0-9-]`, so there is no path injection.
- **Old site data:** an old `site-data.json` without `schema_version` fails the build with a clear error.
- **Trigger loop:** the bot data commit only touches `data/` and `reports/`, and GITHUB_TOKEN pushes do not re-trigger workflows.
- **Jekyll:** an Actions Pages deploy does not run Jekyll, so `_next/` is served.

## Unresolved questions
- I did not verify that the GitHub Pages project site serves `out/404.html` for `/scrapcast/*` misses. The local static server returned its own 404 page.
- I did not check whether `collect` writes anything partial or misleading when run in the middle of the day (relevant to finding 1).
