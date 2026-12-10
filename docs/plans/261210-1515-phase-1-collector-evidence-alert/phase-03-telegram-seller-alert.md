# Phase 03 — Telegram seller alert

**Priority:** medium · **Status:** DEFERRED 2026-12-10 · **Effort:** ~1h · **Depends on:** phases 01–02

> Deferred by the user: they will follow prices on the web themselves first. Resume when they ask.
> When resuming, also decide: alert base = last yard quote vs last yard CHANGE (phase-02 review:
> yards lag 1–2 weeks, so a repeated unchanged quote may not mean the world move was priced in);
> drivers per item may change after the observations O1–O7 in plan.md are re-checked.

## Requirements
- Audience: the user as a **seller**. Message is a hint, never financial advice.
- For each item: world driver % change since the item's **last yard price** (base = driver on the last `as_of_date` before that yard day).
  - ≤ −threshold → "Giá thế giới đã giảm X% từ ngày D → vựa có thể hạ giá trong ~2–10 ngày → cân nhắc bán sớm."
  - ≥ +threshold → "… đã tăng X% → vựa có thể tăng giá → cân nhắc giữ hàng vài ngày."
  - otherwise silent. Default threshold 2% (open question).
- Skip items whose driver data is missing/SUSPECT; say so in the message footer.
- **Dedupe:** one alert per item per direction until a new yard price for that item appears (state in `data/alerts.csv`).
- **Self-scoring:** every alert is logged (`date, item, direction, world_move, yard_price_at_alert`); the evidence report later checks whether the yard moved that way within 10 days.
- Footer: evidence progress per item (e.g. "Nhôm 4/15 lần đổi giá"), data freshness, link to `reports/evidence.md`.

## Telegram
- Bot created by the user with @BotFather; `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID` from env (GitHub secrets). Never in code or repo.
- Plain `requests.post` to `https://api.telegram.org/bot<token>/sendMessage`; failure logged, run still succeeds.
- `--dry-run` prints the message instead of sending (used in tests and local checks).

## Steps
1. `seller_alert.py`: compute signals + message text + dedupe + log; tests with synthetic data.
2. `telegram_sender.py` with dry-run.
3. `cli.py alert`.

## Todo
- [ ] signal + text + dedupe + tests
- [ ] telegram sender (dry-run default in tests)
- [ ] local dry-run on real data

## Success criteria
- Dry run on today's data prints a sensible message (expected: aluminium silent or weak, batteries near threshold).
- Real message reaches the user's Telegram once secrets are set.

## Security
- Token only in env/secrets; message has no personal data beyond prices.
