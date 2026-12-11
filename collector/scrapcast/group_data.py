"""Group page data (phase 09): outlook per group for 3/5/7/10 days, period stats, chart summary.

Built from the per-item cards of web_data (same numbers as the item pages and evidence.md):
  - a group follows its MAIN item = the item quoted most often (ties: first in config.ITEM_GROUPS);
    its since-last-quote world move, lag, evidence and track record are the group's;
  - only a DIRECTION is forecast (up / down / lean / watch / quiet), never a price;
  - every sentence is built here so the web app only displays text and numbers.
Unknown stays None / "?" with a reason; nothing is estimated.
"""
from __future__ import annotations

from datetime import date, timedelta
from statistics import median

from scrapcast import config, signal_log
from scrapcast import world_moves as wm
from scrapcast.site_data import split_fx

PERIODS = (("7", "7 ngày", 7), ("14", "14 ngày", 14), ("30", "30 ngày", 30), ("91", "3 tháng", 91),
           ("ytd", "Từ đầu năm", None))
BRENT_NOTE = " (EIA ra số theo tuần)"


# ---- formatting (Vietnamese: 1.234,5) ----
def num(x: float | None, digits: int = 1) -> str:
    if x is None:
        return "?"
    s = f"{abs(x):,.{digits}f}".replace(",", "_").replace(".", ",").replace("_", ".")
    if "," in s:
        s = s.rstrip("0").rstrip(",")
    return ("-" if x < 0 and s != "0" else "") + s


def signed(x: float | None) -> str:
    if x is None:
        return "?"
    s = num(abs(x))
    return s + "%" if s == "0" else ("+" if x > 0 else "−") + s + "%"


def dm(day: str) -> str:
    return f"{day[8:10]}/{day[5:7]}"


def _sign(x: float | None, floor: float) -> int | None:
    return None if x is None else 0 if abs(x) < floor else (1 if x > 0 else -1)


def kind(world_pct: float | None, yard_pct: float | None) -> str:
    """How the yard moved vs the world between two quotes: unknown (world "?"), flat (world < 1%),
    yard_flat (world moved, yard < 0,5%: not a direction), same / opp."""
    ws, ys = _sign(world_pct, config.MATCH_MIN_WORLD_PCT), _sign(yard_pct, config.NOISE_FLOOR_PCT)
    if ws is None:
        return "unknown"
    if ws == 0:
        return "flat"
    if not ys:
        return "yard_flat"
    return "same" if ws == ys else "opp"


def fx_note(src: float | None, fx: float | None, ccy: str) -> str:
    """ "USD −1,6% · tỷ giá +0,2%" — empty when the move is not in VND."""
    return "" if src is None or fx is None else f"{ccy} {signed(src)} · tỷ giá {signed(fx)}"


def _after(day: str) -> str:
    return (date.fromisoformat(day) + timedelta(days=1)).isoformat()


def trust(n: int) -> str:
    lo, hi = config.EVIDENCE_TARGETS
    return "cao" if n >= hi else "vừa" if n >= lo else "thấp" if n > 0 else "chưa có"


# ---- main item, outlook ----
def main_item(cards: list[dict]) -> dict:
    """Rule B: most yard quotes; ties -> first card (cards come in config.ITEM_GROUPS order)."""
    return max(cards, key=lambda c: (len(c["yard"]), -cards.index(c)))


def _quiet_reason(since: dict, last_day: str, today: str, label: str, driver: str) -> str:
    if since["pct"] is None:
        if since["reason"].startswith("không có dữ liệu thế giới mới"):
            if driver == "BRENT_FRED":                   # normal: EIA publishes weekly
                return f"chưa đo được: chưa có phiên {label} nào sau lần vựa báo giá {dm(last_day)}{BRENT_NOTE}"
            return f"chưa đo được: thiếu giá {label} ngày thường gần đây (có thể lỗi thu thập)"
        return f"chưa đo được: {since['reason']}"
    if since["reason"] == "không có phiên giao dịch nào ở giữa":
        return (f"vựa vừa báo giá hôm nay ({dm(last_day)})" if last_day == today
                else f"chưa có phiên {label} mới từ lần báo giá {dm(last_day)}")
    return f"thế giới đổi dưới {num(config.LEAN_PCT)}% từ lần báo giá cuối ({dm(last_day)})"


def outlook(main: dict, label: str, h: int, today: str, ccy: str = "USD") -> dict:
    """Direction for the next h days from the main item's world move since its last quote."""
    since, ev, last = main["since_last"], main["evidence"], main["last_day"]
    lag, (hits, n_win) = ev["lag"], ev["window_match"]
    p = since["pct"]
    note = fx_note(since.get("pct_src"), since.get("fx_pct"), ccy)
    facts = {"world": "?" if p is None else f"{label} {'↑' if p >= 0 else '↓'} {num(abs(p))}% từ {dm(last)}",
             "fx": note,
             "lag": f"{lag['min']}–{lag['max']} ngày" if lag else "chưa biết",
             "hist": f"cùng chiều {hits}/{n_win}" if n_win else "chưa có"}
    out = {"dir": 0, "facts": facts, "note": "", "short": "", "quiet": ""}
    if p is None or abs(p) < config.LEAN_PCT:
        reason = _quiet_reason(since, last, today, label, main["driver"])
        why = (f"Vựa vừa báo giá {main['item']} hôm nay ({dm(last)}), chưa có gì để so."
               if reason.startswith("vựa vừa") else reason[0].upper() + reason[1:] + ".")
        return {**out, "bucket": "unknown" if p is None else "quiet",
                "label": "Chưa đo được" if p is None else "→ Đứng yên", "quiet": reason, "why": why}
    d = 1 if p > 0 else -1
    word = "tăng" if d > 0 else "giảm"
    vnd_txt = f" theo VND ({note})" if note else ""
    base = f"{label} {word} {num(abs(p))}%{vnd_txt} từ lần vựa báo giá {main['item']} {dm(last)}."
    lag_txt = f" Vựa thường đổi sau {lag['min']}–{lag['max']} ngày." if lag else " Chưa biết vựa thường chậm bao lâu."
    hist_txt = f" Trước đây đi cùng chiều thế giới {hits}/{n_win} lần." if n_win else ""
    if abs(p) < config.ALERT_THRESHOLD_PCT:
        note = f"Chưa tới {num(config.ALERT_THRESHOLD_PCT)}%: chỉ đáng để ý nếu thế giới đi tiếp."
        return {**out, "bucket": "lean", "dir": d, "label": f"◐ Nghiêng {word}", "short": f"nghiêng {word}",
                "note": note, "why": f"{base} {note}"}
    if lag and h < lag["min"]:
        note = f"{h} ngày có thể chưa đủ để vựa đổi giá."
        return {**out, "bucket": "watch", "dir": d, "label": f"⏱ {word.capitalize()} nhưng có thể chưa kịp",
                "short": f"có thể {word}, nhưng vựa thường chậm {facts['lag']}", "note": note,
                "why": f"{base}{lag_txt}{hist_txt} {h} ngày có thể chưa đủ."}
    return {**out, "bucket": "up" if d > 0 else "down", "dir": d,
            "label": f"{'▲' if d > 0 else '▼'} Có thể {word}", "short": f"có thể {word}",
            "why": f"{base}{lag_txt}{hist_txt}"}


# ---- group yard index + period stats ----
def yard_index(cards: list[dict]) -> list[tuple[str, float, float | None]]:
    """(day, level, step %): on each quote day, step = median % change of the items re-quoted that day
    vs their own previous price (None when only first quotes); level starts at 100."""
    days = sorted({d for c in cards for d, _ in c["yard"]})
    level, out = 100.0, []
    for day in days:
        changes = []
        for c in cards:
            k = next((i for i, (d, _) in enumerate(c["yard"]) if d == day), None)
            if k:
                changes.append((c["yard"][k][1] / c["yard"][k - 1][1] - 1) * 100)
        step = median(changes) if changes else None
        if step is not None:
            level *= 1 + step / 100
        out.append((day, level, step))
    return out


def period_range(key: str, n: int | None, today: str) -> tuple[str, str]:
    t = date.fromisoformat(today)
    return (f"{t.year}-01-01" if n is None else (t - timedelta(days=n)).isoformat()), today


def _yard_change(index, start: str, end: str) -> tuple[float | None, str | None]:
    """Group yard % over (start, end]; when there is no quote on/before start, measure from the first
    quote inside and return its day (shown as "từ dd/mm")."""
    y0 = next((x for x in reversed(index) if x[0] <= start), None)
    yard_from = None
    if y0 is None:
        y0 = next((x for x in index if start < x[0] <= end), None)
        yard_from = y0[0] if y0 else None
    y1 = next((x for x in reversed(index) if x[0] <= end), None)
    if y0 is None or y1 is None or (yard_from and y1[0] == y0[0]):
        return None, yard_from                    # one quote only: nothing to compare
    return round((y1[1] / y0[1] - 1) * 100, 2), yard_from


def _world_change(points: list[wm.Point], driver: str, start: str, end: str, rows: dict) -> dict:
    """World % (VND when FX exists) from what was known at start to what is known at end, plus the same move
    in the series' own currency and the FX part; a series starting inside the period is measured from its
    first value (world_from)."""
    chained = driver.startswith("SHFE_")
    begin, world_from = start, None
    m = wm.move(points, _after(begin), _after(end), chained=chained, fx_rows=rows)
    if m.pct is None and wm.last_index_before(points, _after(start)) is None:
        first = next((p for p in points if start < p.day <= end), None)
        if first:
            begin = world_from = first.day
            m = wm.move(points, _after(begin), _after(end), chained=chained, fx_rows=rows)
    src, fx = split_fx(m, wm.move(points, _after(begin), _after(end), chained=chained))
    return {"world_pct": None if m.pct is None else round(m.pct, 2), "world_from": world_from,
            "world_fx": m.fx_included, "world_src_pct": src, "world_fx_pct": fx}


def _stats(index, points, driver, start, end, rows) -> dict:
    yard_pct, yard_from = _yard_change(index, start, end)
    days = sum(1 for d, _, s in index if start < d <= end and s is not None and abs(s) >= config.NOISE_FLOOR_PCT)
    return {"yard_pct": yard_pct, "yard_from": yard_from, **_world_change(points, driver, start, end, rows),
            "change_days": days}


def _at(points: list[list], day: str):
    return next((p for p in reversed(points) if p[0] <= day), None)


def chart_summary(main: dict, world: dict, start: str, end: str) -> dict:
    """The sentence above the chart. World values in the series' own unit, as drawn on the chart."""
    carry = next((q for q in reversed(main["yard"]) if q[0] <= start), None)
    inside = [q for q in main["yard"] if start < q[0] <= end]
    real = ([carry] if carry else []) + inside
    pts = world["points"]
    wa = _at(pts, start) or next((p for p in pts if p[0] > start), None)
    wz = _at(pts, end)
    w_pct = None if not (wa and wz) else round((wz[1] / wa[1] - 1) * 100, 2)
    out = {"quotes": len(inside), "yard_first": None, "yard_last": None, "yard_pct": None,
           "world_first": wa[1] if wa else None, "world_last": wz[1] if wz else None, "world_pct": w_pct,
           "world_from": wa[0] if wa and wa[0] > start else None, "direction": None}
    if real:
        y0, y1 = real[0][1], real[-1][1]
        out.update(yard_first=y0, yard_last=y1)
        if len(real) >= 2:                          # one quote: nothing to compare -> % stays None
            out["yard_pct"] = round((y1 / y0 - 1) * 100, 2)
            out["direction"] = kind(w_pct, out["yard_pct"])
    return out


def _bands(main: dict) -> list[dict]:
    """Main item's evidence intervals (world = session before each quote day, VND) as chart bands."""
    out = []
    for iv in main["intervals"]:
        out.append({"from": iv["prev_day"], "to": iv["day"], "world_pct": iv["world_pct"],
                    "yard_pct": iv["change_pct"], "kind": kind(iv["world_pct"], iv["change_pct"])})
    return out


def _item_row(c: dict) -> dict:
    last, prev = c["yard"][-1], (c["yard"][-2] if len(c["yard"]) > 1 else None)
    return {"item": c["item"], "slug": c["slug"], "unit": c["unit"], "last_day": last[0], "last_price": last[1],
            "prev_price": prev[1] if prev else None,
            "change_pct": round((last[1] / prev[1] - 1) * 100, 2) if prev else None}


def build_group(key: str, name: str, cards: list[dict], world: dict, rows: dict, today: str) -> dict:
    main = main_item(cards)
    driver, label = main["driver"], world["label"]
    ccy = world["unit"].split("/")[0]
    points = wm.load_points(rows, driver)
    index = yard_index(cards)
    periods = {}
    for pkey, plabel, n in PERIODS:
        start, end = period_range(pkey, n, today)
        span = (date.fromisoformat(end) - date.fromisoformat(start)).days
        prev_start = (date.fromisoformat(start) - timedelta(days=span)).isoformat()
        periods[pkey] = {"label": plabel, "start": start, "end": end, "prev_start": prev_start,
                         **_stats(index, points, driver, start, end, rows),
                         "prev": _stats(index, points, driver, prev_start, start, rows),
                         "chart": chart_summary(main, world, start, end)}
    n_changes = main["evidence"]["changes"]
    return {"key": key, "name": name, "driver": driver, "world_label": label, "world_unit": world["unit"],
            "main": main["item"], "main_slug": main["slug"], "unit": main["unit"],
            "since": {**{k: main["since_last"].get(k) for k in ("pct", "fx_included", "reason", "pct_src", "fx_pct")},
                      "day": main["last_day"], "fx_note": fx_note(main["since_last"].get("pct_src"),
                                                                  main["since_last"].get("fx_pct"), ccy)},
            "outlook": {str(h): outlook(main, label, h, today, ccy) for h in signal_log.HORIZONS},
            "lag": main["evidence"]["lag"], "match": main["evidence"]["window_match"],
            "trust": {"n": n_changes, "target": config.EVIDENCE_TARGETS[0], "level": trust(n_changes)},
            "track": main.get("horizon_scores", {}), "bands": _bands(main),
            "items": [_item_row(c) for c in cards], "periods": periods}


def build(cards: list[dict], world_series: dict, rows: dict, today: str) -> list[dict]:
    """One entry per config.ITEM_GROUPS group that has at least one quoted item with world data."""
    by_item = {c["item"]: c for c in cards if c.get("driver") and c.get("since_last")}
    out = []
    for key, name, items in config.ITEM_GROUPS:
        group_cards = [by_item[i] for i in items if i in by_item]
        if not group_cards:
            continue
        driver = group_cards[0]["driver"]
        if driver not in world_series:
            continue
        out.append(build_group(key, name, group_cards, world_series[driver], rows, today))
    return out
