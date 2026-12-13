# Phase 17 — Telegram message when a group's outlook changes

**Priority:** medium · **Status:** **done, pushed `9f86add` 13/12; live (bot + secrets set, first message received 10:53)** · **Effort:** ~1,5–2h (+ ~15 min user: bot + secrets)
· **Depends on:** 16 (one outlook per group), 18 (base = last price change) · Replaces `phase-03-telegram-seller-alert.md`
(per item, deferred 12-10). User 12-12: "muốn, nhưng để sau"; 13/12: "làm telegram luôn".

## Goal
The user does not have to open the web every morning: one Telegram message only when the page's call for a group
CHANGES (e.g. Nhôm "đứng yên" → "▼ có thể giảm"), with the same numbers as the web. A hint, never advice.

## When to send (proposed — question 1)
- State per group = the page's outlook at the panel horizon (`outlook["10"]`, same as the DỰ KIẾN panel):
  `up` → **tăng**, `down` → **giảm**, `watch` → tăng/giảm by `dir` (still a ±2% call, "⏱ có thể chưa kịp"),
  `lean` / `quiet` → **đứng yên** (< 2% is "chưa có dấu hiệu rõ" on the page), `unknown` → **skipped**
  (keeps the last known state: "?" is never a change).
- Compare with the last state per group in `data/alerts.csv` (date, time, group, state, label, world). Any group changed →
  ONE message for all changed groups + "Chưa đổi: …" + link. Nothing changed → no message, nothing logged.
- First run (no alerts.csv yet) → one summary message of all groups so the user sees it works.
- Several runs a day are safe: the `daily-data` concurrency group already queues runs; a state is logged once sent.

## Message (example, built only from `site-data.json`)
```
ScrapCast — dự kiến đổi (14/12)
• Nhôm các loại: đứng yên → ▼ có thể giảm
  Nhôm LME ↓ 3,1% từ lúc vựa đổi giá 05/12 · vựa có thể đổi khoảng 21/12–24/12 (độ trễ đo từ 2 lần)
Chưa đổi: Đồng, Bình ắc quy, Sắt (đứng yên) · Nhớt (?)
Nên xem lại: sáng thứ Ba 15/12 (Nhôm các loại, Đồng)
Xem: https://scrapcastcheck.vercel.app/
Chỉ là gợi ý theo giá thế giới, không phải lời khuyên mua bán.
```

## Code
1. `collector/scrapcast/alert.py` (pure parts tested): `group_state(group)`, `changes(groups, last_states)`,
   `message(changes, groups, today)`, `send(text, token, chat_id)` (POST `https://api.telegram.org/bot<token>/sendMessage`,
   timeout 20 s, 1 retry on network/5xx). Errors are printed WITHOUT the URL (the URL contains the token).
2. `cli.py alert [--dry-run]`: reads `data/site-data.json` (just written by `site`) + `data/alerts.csv`.
   - `--dry-run`: print the message, send nothing, log nothing.
   - Secrets missing (`TELEGRAM_BOT_TOKEN` / `TELEGRAM_CHAT_ID`): print "Telegram chưa cài — bỏ qua", exit 0, **log nothing**
     (so the first run with secrets sends the summary).
   - Send failed: print the reason, exit 0, **log nothing** (next run tries again). The daily run stays green.
   - Sent: append one row per changed group to `alerts.csv`.
3. `daily.yml`, job `data`: step `python -m scrapcast.cli alert` after `site --record-signals`, before "Save data"
   (so alerts.csv is committed), `env:` the 2 secrets, `continue-on-error: true`. Push runs never alert (no data job).

## User steps (~15 min, the token never goes into the chat or the repo)
1. Telegram → @BotFather → `/newbot` → copy the token.
2. Send the bot one message (or add it to the family group and send a message there).
3. Open `https://api.telegram.org/bot<token>/getUpdates` in your browser → `"chat":{"id": …}` = chat id
   (a group id starts with `-`).
4. GitHub → repo → Settings → Secrets and variables → Actions → New secret: `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`.
5. Run workflow once → the summary message arrives.

## Tests (fake data, no network)
- state mapping for every bucket; unknown keeps the last state; lean is "đứng yên".
- no alerts.csv → summary; same states → no message; one change → one message with "Chưa đổi"; two changes → one message.
- missing secrets / send error → nothing logged; dry-run → nothing sent or logged; the error text never contains the token.

## Open questions (user)
1. **When:** only when a group changes state (đứng yên ↔ tăng ↔ giảm), "?" ignored — OK? Or also count "nhẹ" (1–2%)?
   (proposed: only ±2%, same as the page's ▲/▼)
2. **Who:** only you, or a family group chat? (the code is the same; only the chat id differs)
3. Also a short reminder on a group's "Nên xem lại" morning even if nothing changed? (proposed: not now — fewer messages)

## Risks
- Telegram down / token revoked → no message that day, the run stays green; next run retries (state not logged).
- A public repo: `alerts.csv` holds only dates, group names and states — no chat id, no token.

## Decisions 13/12 (user)
- Only to the user (private chat). Changes only + a **Monday summary** ("bot vẫn chạy"); no recheck-day reminder.
- **Short and plain**: one line per group, the direction in capitals, one reason in brackets (world % + when the yard
  may follow), "Các loại khác: chưa đổi", "Xem lại: dd/mm", the link. Details stay on the web. No disclaimer line.
- Also a message when a group goes back to "ĐỨNG YÊN" (yard changed price / world turned back). A moved "Xem lại" day or
  expected range alone is not a change.

## Progress 13/12
- `collector/scrapcast/alert.py` (state, changes, change/summary text, plan, send, log), `cli.py alert [--dry-run]`,
  `daily.yml` step after `site --record-signals` (`continue-on-error`, 2 secrets). `group_data` outlook key `expect_days`.
  alerts.csv: date, time, kind (first | change | weekly), group, state — every group's state after each accepted message.
- Tests: 192 Python (+16 alert). Dry-run on real data 13/12: first = summary; with a fake "yesterday flat" log:
  "📢 ScrapCast 13/12 / Nhôm các loại: có thể GIẢM ▼ / (thế giới đã giảm 3,1%, vựa thường giảm sau 10–13 ngày → khoảng 21–24/12)".

## Update 13/12 afternoon — clearer message (user: "tin nhắn report chưa ok lắm")
Each group starts with a symbol (▲ ▼ ↗ ↘ → ?); a ▲/▼ group shows the yard price and a second line "thế giới −3,1% từ 05/12 ·
vựa thường theo sau 10–13 ngày → khoảng 21–24/12"; the other groups keep one line with their OWN "— xem lại dd/mm" (merged when
same words + same day); Nhớt "? chờ giá dầu mới (EIA, giữa tuần)". Headers: "📋 ScrapCast dd/mm — các ngày tới" (Monday),
"📢 ScrapCast dd/mm — có thay đổi" (change), "✅ ScrapCast đã bật — dd/mm, các ngày tới" (first). Tests 192.
