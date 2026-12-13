"""Telegram message when a group's outlook changes (phase 17), plus a short summary on Monday mornings.

Reads data/site-data.json (the same numbers as the web) and data/alerts.csv (what was last sent per group).
  - state per group = the DỰ KIẾN panel's call (longest horizon): up / down (±2%, incl. "⏱ có thể chưa kịp"),
    flat (< 2%: "chưa có dấu hiệu rõ"), None = unknown ("?" is never a change: the last known state is kept);
  - a message only when a state changed; first run (no alerts.csv) = summary, so the user sees it works;
  - Monday: one summary even without a change ("bot vẫn chạy"), once per day;
  - nothing is logged unless Telegram accepted the message (missing secrets / error -> next run tries again).
Short and plain on purpose (user 13/12): one line per group, the direction in capitals, details stay on the web.
"""
from __future__ import annotations

import csv
import json
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import requests

from scrapcast import config

ALERTS_FILE = config.DATA_DIR / "alerts.csv"
FIELDS = ["date", "time", "kind", "group", "state"]   # kind: first | change | weekly
SITE_URL = "scrapcastcheck.vercel.app"
API = "https://api.telegram.org/bot{token}/sendMessage"
TIMEOUT_SECONDS = 20
VN_TZ = ZoneInfo("Asia/Ho_Chi_Minh")
SUMMARY_WEEKDAY = 0                                     # Monday


def group_state(g: dict, h: str) -> str | None:
    o = g["outlook"][h]
    b = o["bucket"]
    if b in ("up", "down"):
        return b
    if b == "watch":
        return "up" if o["dir"] > 0 else "down"
    if b in ("lean", "quiet"):
        return "flat"
    return None                                         # unknown


def last_states(rows: list[dict]) -> dict[str, str]:
    """group name -> state in the latest row that has one (file order = time order)."""
    out: dict[str, str] = {}
    for r in rows:
        if r["state"]:
            out[r["group"]] = r["state"]
    return out


def changes(groups: list[dict], h: str, last: dict[str, str]) -> list[tuple[dict, str | None, str]]:
    """(group, old state, new state) for groups whose known state differs from the last one sent."""
    out = []
    for g in groups:
        new = group_state(g, h)
        if new is not None and last.get(g["name"]) != new:
            out.append((g, last.get(g["name"]), new))
    return out


# ---- text ----
def _dm(day: str) -> str:
    return f"{day[8:10]}/{day[5:7]}"


def _num(x: float) -> str:
    return f"{abs(x):.1f}".rstrip("0").rstrip(".").replace(".", ",")


def _span(days: list[str]) -> str:
    """21–24/12, or 28/12–02/01 across months, or 21/12 for one day."""
    a, b = days
    if a == b:
        return _dm(a)
    return f"{a[8:10]}–{_dm(b)}" if a[5:7] == b[5:7] else f"{_dm(a)}–{_dm(b)}"


def line(g: dict, h: str) -> str:
    """'có thể GIẢM ▼' / 'giảm nhẹ, chưa rõ' / 'đứng yên' / 'chưa có số' — the call in a few words."""
    o = g["outlook"][h]
    state = group_state(g, h)
    if state == "up":
        return "có thể TĂNG ▲"
    if state == "down":
        return "có thể GIẢM ▼"
    if o["bucket"] == "lean":
        return f"{'tăng' if o['dir'] > 0 else 'giảm'} nhẹ, chưa rõ"
    return "đứng yên" if state == "flat" else "chưa có số"


def why(g: dict, h: str, old: str | None) -> str:
    """One short reason in brackets: how much the world moved and when the yard may follow / what reset it."""
    o, since = g["outlook"][h], g["since"]
    pct = since.get("pct")
    state = group_state(g, h)
    if state in ("up", "down") and pct is not None:
        word = "tăng" if pct > 0 else "giảm"
        txt = f"thế giới đã {word} {_num(pct)}%"
        if g.get("lag"):
            txt += f", vựa thường {word} sau {g['lag']['min']}–{g['lag']['max']} ngày"
            if o.get("expect_days"):
                txt += f" → khoảng {_span(o['expect_days'])}"
        return f"({txt})"
    if state == "flat" and old in ("up", "down"):
        if since.get("kind") == "change" and since.get("day") == since.get("last_quote"):
            return f"(vựa đã đổi giá {_dm(since['day'])})"
        return "(thế giới đã quay lại)" if pct is None else f"(thế giới giờ chỉ còn đổi {_num(pct)}%)"
    return ""


def _recheck(groups: list[dict]) -> str:
    days = sorted(g["recheck"]["day"] for g in groups if (g.get("recheck") or {}).get("day"))
    return f"Xem lại: {_dm(days[0])}" if days else ""


def change_message(site: dict, h: str, changed: list[tuple[dict, str | None, str]]) -> str:
    names = {g["name"] for g, _, _ in changed}
    out = [f"📢 ScrapCast {_dm(site['today'])}"]
    for g, old, new in changed:
        verb = "về ĐỨNG YÊN" if new == "flat" else line(g, h)
        out.append(f"{g['name']}: {verb}")
        w = why(g, h, old)
        if w:
            out.append(w)
    out.append("")
    if any(g["name"] not in names for g in site["groups"]):
        out.append("Các loại khác: chưa đổi")
    out += [x for x in (_recheck(site["groups"]), SITE_URL) if x]
    return "\n".join(out)


def summary_message(site: dict, h: str, first: bool = False) -> str:
    """Every group's call; groups with the same words share one line ('Bình ắc quy, Sắt: đứng yên')."""
    head = (f"✅ ScrapCast đã bật — dự kiến hiện tại ({_dm(site['today'])})" if first
            else f"📋 ScrapCast tuần này ({_dm(site['today'])})")
    by_line: dict[str, list[str]] = {}
    for g in site["groups"]:
        by_line.setdefault(line(g, h), []).append(g["name"])
    out = [head] + [f"{', '.join(n)}: {t}" for t, n in by_line.items()]
    return "\n".join(out + [x for x in (_recheck(site["groups"]), SITE_URL) if x])


# ---- decide, send, log ----
def plan(site: dict, rows: list[dict], weekday: int) -> list[tuple[str, str]]:
    """Messages to send this run: [(kind, text)]. first -> one summary; else change and/or Monday summary."""
    h = str(max(site["horizons"]))
    today = site["today"]
    if not rows:
        return [("first", summary_message(site, h, first=True))]
    out = []
    changed = changes(site["groups"], h, last_states(rows))
    if changed:
        out.append(("change", change_message(site, h, changed)))
    if weekday == SUMMARY_WEEKDAY and not any(r["date"] == today and r["kind"] in ("weekly", "first") for r in rows):
        out.append(("weekly", summary_message(site, h)))
    return out


def send(text: str, token: str, chat_id: str) -> str | None:
    """None when Telegram accepted it, else a short reason — never the URL (it contains the token)."""
    for _ in range(2):                                     # one retry on network / 5xx
        try:
            resp = requests.post(API.format(token=token), timeout=TIMEOUT_SECONDS,
                                 json={"chat_id": chat_id, "text": text, "disable_web_page_preview": True})
        except requests.RequestException as exc:
            reason = f"lỗi mạng ({type(exc).__name__})"
            continue
        if resp.status_code < 500:
            break
        reason = f"Telegram HTTP {resp.status_code}"
    else:
        return reason
    try:
        body = resp.json()
    except ValueError:
        body = {}
    if resp.status_code == 200 and body.get("ok"):
        return None
    desc = body.get("description", "")
    return f"Telegram HTTP {resp.status_code} {desc}".strip().replace(token, "<token>")


def load(path: Path = ALERTS_FILE) -> list[dict]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def append(rows: list[dict], path: Path = ALERTS_FILE) -> None:
    new = not path.exists()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        if new:
            w.writeheader()
        w.writerows(rows)


def run(site_path: Path, token: str | None, chat_id: str | None, dry_run: bool = False,
        path: Path = ALERTS_FILE, now: datetime | None = None, sender=send) -> list[str]:
    """Send what plan() says; log every group's state after each accepted message. Returns lines to print."""
    site = json.loads(site_path.read_text(encoding="utf-8"))
    now = (now or datetime.now(VN_TZ)).astimezone(VN_TZ)
    rows = load(path)
    todo = plan(site, rows, date.fromisoformat(site["today"]).weekday())
    if not todo:
        return ["alert: không có gì đổi — không nhắn"]
    if dry_run:
        return [f"alert (dry-run, {kind}):\n{text}" for kind, text in todo]
    if not token or not chat_id:
        return ["alert: Telegram chưa cài (TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID) — bỏ qua"]
    h = str(max(site["horizons"]))
    out = []
    for kind, text in todo:
        err = sender(text, token, chat_id)
        if err:
            out.append(f"alert: gửi {kind} lỗi — {err} (lượt sau thử lại)")
            continue
        append([{"date": site["today"], "time": now.strftime("%H:%M"), "kind": kind, "group": g["name"],
                 "state": group_state(g, h) or ""} for g in site["groups"]], path)
        out.append(f"alert: đã gửi {kind}")
    return out
