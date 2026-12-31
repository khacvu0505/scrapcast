"""Prediction history per group (phase 13): "Dự kiến giá vựa — hôm nay, các ngày tới, và các lần trước".

For the group's MAIN item (same as the group page):
  - every morning D since its first quote gets the call the page shows at 06:30: world move (VND) from the
    session before the last quote BEFORE D to what was known before D — world_moves.move, no look-ahead.
    Days in data/signals.csv with the same base quote are "bot đã ghi" (logged %), the rest "tính lại";
  - each later yard quote is scored once per horizon N: the call shown on the morning exactly N days before
    it, vs the yard move from the price in force that morning (the call's base) to the quote.
    No fallback: a morning before the first quote -> status "none". "Chưa có tín hiệu" is right when the yard held;
  - the "vựa giữ giá" guess is counted on the same quotes (hold);
  - while the yard has not quoted again: which call a quote TOMORROW would be scored on, the world since that
    morning (a hint, never scored), and when today's call gets scored.
Recomputed rows use today's Sheet (a price typed in late counts) — the page says so.
"""
from __future__ import annotations

from datetime import date, timedelta

from scrapcast import config, signal_log
from scrapcast import world_moves as wm
from scrapcast.group_data import LEVEL_DIR, LEVEL_LABELS, base_phrase, dm, level, signed
from scrapcast.site_data import base_day, split_fx

RECENT_SESSIONS = 10
HINT_FLAT_PCT = config.LEAN_PCT        # world after the call under this = "gần như đi ngang"


def _add(day: str, n: int) -> str:
    return (date.fromisoformat(day) + timedelta(days=n)).isoformat()


def _r1(x: float | None) -> float | None:
    return None if x is None else round(x, 1)


def _sign(x: float) -> int:
    return 0 if abs(x) < config.NOISE_FLOOR_PCT else (1 if x > 0 else -1)


def _series(main: dict, rows: dict) -> tuple[list[wm.Point], dict]:
    """Main item's world points + the move() options used by the page (SHFE chained, suspect days)."""
    pts = wm.load_points(rows, main["driver"])
    return pts, dict(chained=main["driver"].startswith("SHFE_"),
                     suspect=wm.suspect_days(pts, [wm.load_points(rows, c) for c in main.get("crosses", [])]))


def mornings(main: dict, rows: dict, today: str, logged: list[dict], strong: dict | None) -> dict[str, dict]:
    """day -> the call shown that morning (main item). World measured from base_day() of the quotes before that day
    (phase 18: the last price change, max BASE_MAX_DAYS back); base_price = the price in force that morning."""
    item = main["item"]
    pts, args = _series(main, rows)
    bot = {r["date"]: r for r in logged if r["item"] == item}
    yard = [tuple(q) for q in main["yard"]]
    out: dict[str, dict] = {}
    for k, (bday, bprice) in enumerate(yard):
        last = yard[k + 1][0] if k + 1 < len(yard) else today   # the next quote's own morning still counts
        d = _add(bday, 1)
        while d <= last:
            wday, kind = base_day(yard[:k + 1], d)
            m = wm.move(pts, wday, d, fx_rows=rows, **args)
            src, fx = split_fx(m, wm.move(pts, wday, d, **args))
            pct, was_logged = _r1(m.pct), False
            r = bot.get(d)
            # what the page really showed that morning — only if it was measured from the same base (rows logged
            # before phase 18 have no base_day: they were measured from the last quote)
            if r and r["last_yard_day"] == bday and (r.get("base_day") or r["last_yard_day"]) == wday:
                was_logged = True
                logged_pct = None if r["world_pct"] == "" else round(float(r["world_pct"]), 1)
                if logged_pct != pct:                             # data changed since: keep the logged %, drop the split
                    pct, src, fx = logged_pct, None, None
            lv = level(pct, strong)
            out[d] = {"day": d, "base_day": wday, "base_kind": kind, "base_price": bprice, "pct": pct, "src": _r1(src),
                      "fx": _r1(fx), "level": lv, "label": LEVEL_LABELS[lv], "logged": was_logged}
            d = _add(d, 1)
    return out


def _verdict(dir_: int, actual: int) -> tuple[bool, str]:
    ok = dir_ == actual
    if ok:
        return True, "✓ Đúng — vựa giữ giá" if actual == 0 else "✓ Đúng chiều"
    if dir_ == 0:
        return False, "✗ Vựa vẫn đổi"
    return False, "✗ Vựa giữ giá" if actual == 0 else "✗ Sai chiều"


def score_rows(yard: list, calls: dict[str, dict], h: int) -> list[dict]:
    """One row per yard quote after the first (oldest first), scored on the call made exactly h days before."""
    out = []
    for k in range(1, len(yard)):
        (pday, pprice), (day, price) = yard[k - 1], yard[k]
        call_day = _add(day, -h)
        call = calls.get(call_day)
        row = {"day": day, "price": price, "prev_day": pday, "prev_price": pprice, "call_day": call_day,
               "call": call, "status": "none", "yard_pct": None, "actual": None, "ok": None, "verdict": ""}
        if call is None:
            row["verdict"] = f"Sáng {dm(call_day)} trang chưa có dự kiến (trước lần báo giá đầu {dm(yard[0][0])})."
        elif call["level"] == "unknown":
            row.update(status="unknown", verdict="Không chấm — sáng đó chưa có số thế giới")
        else:
            pct = (price / call["base_price"] - 1) * 100
            actual = _sign(pct)
            ok, verdict = _verdict(LEVEL_DIR[call["level"]], actual)
            row.update(status="scored", yard_pct=round(pct, 1), actual=actual, ok=ok, verdict=verdict)
        out.append(row)
    return out


def summary(scored: list[dict]) -> dict:
    s = [r for r in scored if r["status"] == "scored"]
    return {"n": len(s), "right": sum(r["ok"] for r in s), "hold": sum(r["actual"] == 0 for r in s),
            "marks": [r["ok"] for r in s], "target": config.EVIDENCE_TARGETS[0]}


def _hint(call: dict, after: float | None) -> dict:
    """World from the scored morning to now: a hint, never a yard result."""
    if after is None:
        return {"pct": None, "tone": "unknown", "text": f"thế giới từ sáng {dm(call['day'])} đến nay ? (chưa có số mới)."}
    d, w = LEVEL_DIR.get(call["level"], 0), _sign_world(after)
    if w == 0:
        tone, txt = "flat", "gần như đi ngang"
    elif d == 0:
        tone, txt = "moved", "đã đổi, dù sáng đó chưa có tín hiệu"
    else:
        tone, txt = ("same", "đang đi cùng hướng dự kiến") if w == d else ("opp", "đang đi ngược hướng dự kiến")
    return {"pct": after, "tone": tone, "text": f"thế giới từ sáng {dm(call['day'])} đến nay {signed(after)} → {txt}."}


def _sign_world(x: float) -> int:
    return 0 if abs(x) < HINT_FLAT_PCT else (1 if x > 0 else -1)


def waiting(main: dict, rows: dict, calls: dict[str, dict], today: str, h: int) -> dict | None:
    """The "Chưa báo lại" row for horizon h; None when the yard quoted today (nothing to wait for yet)."""
    last_day, last_price = main["yard"][-1]
    today_call = calls.get(today)
    if today_call is None or last_day >= today:
        return None
    tomorrow = _add(today, 1)
    call = calls.get(_add(tomorrow, -h))
    hint = None
    if call is not None and call["day"] < today:
        pts, args = _series(main, rows)
        hint = _hint(call, _r1(wm.move(pts, call["day"], today, fx_rows=rows, **args).pct))
    return {"last_day": last_day, "last_price": last_price, "tomorrow": tomorrow, "call_day": _add(tomorrow, -h),
            "call": call, "hint": hint, "today_call": today_call, "scored_if": _add(today, h)}


def recent_world(points: list[list], last_quote_day: str, base_text: str = "") -> dict:
    """Last RECENT_SESSIONS sessions (+ the mốc session) with % vs the mốc = the last session before the base day
    (`last_quote_day`; phase 18: the base day, described by `base_text`).
    Series' own unit (SHFE chained), as on the chart."""
    bi = next((i for i in range(len(points) - 1, -1, -1) if points[i][0] < last_quote_day), None)
    start = max(0, min((bi if bi is not None else len(points)) - 1, len(points) - RECENT_SESSIONS))
    base = points[bi] if bi is not None else None
    out = []
    for i in range(start, len(points)):
        day, v = points[i]
        pct = round((v / base[1] - 1) * 100, 2) if base and i > bi else None
        out.append({"day": day, "value": v, "pct": pct, "base": i == bi})
    return {"base": None if base is None else {"day": base[0], "value": base[1]}, "quote_day": last_quote_day,
            "base_text": base_text, "points": out}


def build(main: dict, world: dict, rows: dict, today: str, logged: list[dict], strong: dict | None) -> dict:
    calls = mornings(main, rows, today, logged, strong)
    yard = [tuple(q) for q in main["yard"]]
    per_h = {h: score_rows(yard, calls, h) for h in signal_log.HORIZONS}
    return {
        "first_quote": yard[0][0],
        "rows": {str(h): list(reversed(r)) for h, r in per_h.items()},           # newest first
        "summary": {str(h): summary(r) for h, r in per_h.items()},
        "waiting": {str(h): waiting(main, rows, calls, today, h) for h in signal_log.HORIZONS},
        "recent": recent_world(world["points"], main["since_last"].get("base_day") or yard[-1][0],
                               base_phrase(main["since_last"], yard[-1][0])),
        "logged_from": min((r["date"] for r in logged if r["item"] == main["item"]), default=None),
    }
