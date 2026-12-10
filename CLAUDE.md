# ScrapCast — instructions for Claude Code

**Before anything else, read `docs/HANDOFF.md`.** It holds the current state, decisions already made, next steps,
deadlines and known data traps. Plans and review reports are in `docs/plans/`.

Layout: `collector/` (Python: collects prices, computes every number) → `data/` (CSV, `site-data.json`,
`evidence.md`) → `web/` (Next.js, only displays `data/site-data.json`). Workflow: `.github/workflows/daily.yml`.

Working rules:
- Never run `git commit` or `git push`. Prepare the file list, a commit message and the exact commands; the user runs them.
- Research → plan → user approval → implement step by step → tests → code review → hand over.
- Never invent numbers. Unknown values stay unknown ("?", "chưa đủ dữ liệu").
- Checks: `cd collector && ../.venv/bin/python -m pytest -q` and `cd web && npm test && npm run lint`.
- At the end of a session, update the "Trạng thái" and "Việc tiếp theo" sections of `docs/HANDOFF.md`.
