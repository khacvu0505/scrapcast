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


# ---- text (user 13/12: one line per group, a direction symbol first, the reason only for ▲/▼) ----
SYMBOL = {"up": "▲", "down": "▼", "flat": "→", None: "?"}


def _dm(day: str) -> str:
    return f"{day[8:10]}/{day[5:7]}"


def _num(x: float) -> str:
    return f"{abs(x):.1f}".rstrip("0").rstrip(".").replace(".", ",")


def _pct(x: float) -> str:
    return f"{'−' if x < 0 else '+'}{_num(x)}%"


def _span(days: list[str]) -> str:
    """21–24/12, or 28/12–02/01 across months, or 21/12 for one day."""
    a, b = days
    if a == b:
        return _dm(a)
    return f"{a[8:10]}–{_dm(b)}" if a[5:7] == b[5:7] else f"{_dm(a)}–{_dm(b)}"


def _price(g: dict) -> str:
    """' (53)' = the main item's last yard price; '' when unknown."""
    p = next((i.get("last_price") for i in g.get("items", []) if i.get("item") == g.get("main")), None)
    return "" if p is None else f" ({_num(p)})"


def _recheck(g: dict) -> str:
    day = (g.get("recheck") or {}).get("day")
    return f" — xem lại {_dm(day)}" if day else ""


def _sym(g: dict, h: str) -> str:
    o = g["outlook"][h]
    if o["bucket"] == "lean":
        return "↗" if o["dir"] > 0 else "↘"
    return SYMBOL[group_state(g, h)]


def reason(g: dict, h: str) -> str:
    """Second line of a ▲/▼ group: 'thế giới −3,1% từ 05/12 · vựa thường theo sau 10–13 ngày → khoảng 21–24/12'."""
    o, since = g["outlook"][h], g["since"]
    parts = []
    if since.get("pct") is not None:
        parts.append(f"thế giới {_pct(since['pct'])}" + (f" từ {_dm(since['day'])}" if since.get("day") else ""))
    if g.get("lag"):
        lag = f"vựa thường theo sau {g['lag']['min']}–{g['lag']['max']} ngày"
        if o.get("expect_days"):
            lag += f" → khoảng {_span(o['expect_days'])}"
        parts.append(lag)
    return " · ".join(parts)


def _unknown(g: dict) -> str:
    return "chờ giá dầu mới (EIA, giữa tuần)" if g.get("driver") == "BRENT_FRED" else "chưa có giá thế giới mới"


def group_lines(g: dict, h: str, old: str | None = None, changed: bool = False) -> list[str]:
    """One group: '▼ Nhôm các loại (53): có thể GIẢM' + reason line; others one line with their own 'xem lại'."""
    state, o = group_state(g, h), g["outlook"][h]
    head = f"{_sym(g, h)} {g['name']}"
    if state in ("up", "down"):
        r = reason(g, h)
        return [f"{head}{_price(g)}: có thể {'TĂNG' if state == 'up' else 'GIẢM'}"] + ([f"   {r}"] if r else [])
    if changed and state == "flat":                    # was ▲/▼: say what reset it
        since, pct = g["since"], g["since"].get("pct")
        if since.get("kind") == "change" and since.get("day") == since.get("last_quote"):
            why = f"vựa đã đổi giá {_dm(since['day'])}"
        else:
            why = "thế giới đã quay lại" if pct is None else f"thế giới giờ chỉ còn {_pct(pct)}"
        return [f"{head}{_price(g)}: HẾT TÍN HIỆU tăng/giảm{_recheck(g)}", f"   {why}"]
    if o["bucket"] == "lean":
        return [f"{head}: {'tăng' if o['dir'] > 0 else 'giảm'} nhẹ, chưa rõ{_recheck(g)}"]
    return [f"{head}: {'chưa có tín hiệu' if state == 'flat' else _unknown(g)}{_recheck(g)}"]


def _others(groups: list[dict], h: str) -> list[str]:
    """Groups that are not ▲/▼, same words + same day merged: '→ Bình ắc quy, Sắt: chưa có tín hiệu — xem lại 19/12'."""
    merged: dict[str, list[str]] = {}
    for g in groups:
        text = group_lines(g, h)[0]
        key = text[text.index(":"):]
        merged.setdefault(f"{_sym(g, h)}|{key}", []).append(g["name"])
    return [f"{k.split('|', 1)[0]} {', '.join(n)}{k.split('|', 1)[1]}" for k, n in merged.items()]


def change_message(site: dict, h: str, changed: list[tuple[dict, str | None, str]]) -> str:
    names = {g["name"] for g, _, _ in changed}
    out = [f"📢 ScrapCast {_dm(site['today'])} — có thay đổi", ""]
    for g, old, _ in changed:
        out += group_lines(g, h, old, changed=True)
    if any(g["name"] not in names for g in site["groups"]):
        out.append("Các loại khác: chưa đổi")
    return "\n".join(out + ["", SITE_URL])


def summary_message(site: dict, h: str, first: bool = False) -> str:
    """Every group: ▲/▼ groups first with their reason, then the rest merged by the same words."""
    head = (f"✅ ScrapCast đã bật — {_dm(site['today'])}, các ngày tới" if first
            else f"📋 ScrapCast {_dm(site['today'])} — các ngày tới")
    moving = [g for g in site["groups"] if group_state(g, h) in ("up", "down")]
    rest = [g for g in site["groups"] if g not in moving]
    out = [head, ""]
    for g in moving:
        out += group_lines(g, h)
    out += _others(rest, h)
    return "\n".join(out + ["", SITE_URL])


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
