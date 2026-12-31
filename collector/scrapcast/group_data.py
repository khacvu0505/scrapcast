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

PERIODS = (("3", "3 ngày", 3), ("7", "7 ngày", 7), ("14", "14 ngày", 14), ("30", "30 ngày", 30), ("91", "3 tháng", 91),
           ("ytd", "Từ đầu năm", None), ("365", "12 tháng", 365))   # 365: phase 20 (2025 world prices backfilled)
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


# ---- strength level of a world move vs the mốc (phase 13) ----
# "quiet" was "Đứng yên" until 31/12: it read like "the yard price will not change", but it only means the world has not
# moved enough to say anything (user 31/12). Scoring is unchanged: it is right when the yard held its price.
LEVEL_LABELS = {"very_up": "▲▲ Tăng rất mạnh", "up": "▲ Tăng mạnh", "lean_up": "↗ Tăng nhẹ", "quiet": "→ Chưa có tín hiệu",
                "lean_down": "↘ Giảm nhẹ", "down": "▼ Giảm mạnh", "very_down": "▼▼ Giảm rất mạnh",
                "unknown": "? Chưa đo được"}
LEVEL_DIR = {"very_up": 1, "up": 1, "lean_up": 1, "quiet": 0, "lean_down": -1, "down": -1, "very_down": -1}
LEVEL_WORD = {"very": "rất mạnh", "up": "mạnh", "down": "mạnh", "lean": "nhẹ", "quiet": "chưa có tín hiệu"}


def _stats_points(points: list[list]) -> list[list]:
    """Sessions used for the "rất mạnh" line and "Nên xem lại" (older days are for the charts only, phase 20)."""
    return [p for p in points if p[0] >= config.STATS_FROM]


def strong_line(points: list[list]) -> dict | None:
    """The "rất mạnh" line of one world series: STRONG_QUANTILE of |move over STRONG_WINDOW sessions| in the
    stored history from config.STATS_FROM (series' own unit; SHFE already chained). None with too little history."""
    points = _stats_points(points)
    n = config.STRONG_WINDOW
    moves = sorted(abs(points[i][1] / points[i - n][1] - 1) * 100 for i in range(n, len(points)))
    if len(moves) < config.STRONG_MIN_WINDOWS:
        return None
    return {"pct": round(moves[int(config.STRONG_QUANTILE * (len(moves) - 1))], 1), "n": len(moves),
            "from": points[0][0], "window": n}


def level(pct: float | None, strong: dict | None) -> str:
    """very_up / up / lean_up / quiet / lean_down / down / very_down / unknown for a world move in %."""
    if pct is None:
        return "unknown"
    a, d = abs(pct), "up" if pct > 0 else "down"
    if a < config.LEAN_PCT:
        return "quiet"
    if a < config.ALERT_THRESHOLD_PCT:
        return "lean_" + d
    return ("very_" + d) if strong and a >= strong["pct"] else d


def level_note(pct: float | None, strong: dict | None, label: str) -> str:
    """'−1,4% → nhẹ. Nhẹ 1–2%, mạnh từ 2%, rất mạnh từ 8,1% (…)' — the "Mức đổi" reason."""
    if pct is None:
        return ""
    lv = level(pct, strong)
    word = LEVEL_WORD[lv.split("_")[0]]
    line = (f"rất mạnh từ {num(strong['pct'])}% (lớn hơn {round(config.STRONG_QUANTILE * 100)}% các lần dao động "
            f"{strong['window']} phiên của {label}, {strong['n']} lần đo từ {dm(strong['from'])})"
            if strong else "chưa đủ dữ liệu để tính mức rất mạnh")
    return (f"{signed(pct)} → {word}. Nhẹ {num(config.LEAN_PCT)}–{num(config.ALERT_THRESHOLD_PCT)}%, "
            f"mạnh từ {num(config.ALERT_THRESHOLD_PCT)}%, {line}.")


def base_phrase(since: dict, last_day: str, item: str = "") -> str:
    """What the world move is measured from (phase 18), to follow "từ" / "so với" / "sau":
    change -> 'lúc vựa đổi giá Nhôm 05/12' · first -> 'lần vựa báo giá Nhôm đầu tiên 05/12' ·
    cap -> "29/11, 14 ngày trước" · older data without base_kind -> 'lúc vựa báo giá Nhôm 05/12'."""
    it = f" {item}" if item else ""
    day, kind = since.get("base_day") or last_day, since.get("base_kind")
    if kind == "cap":
        return f"{dm(day)}, {config.BASE_MAX_DAYS} ngày trước"
    if kind == "change":
        return f"lúc vựa đổi giá{it} {dm(day)}"
    if kind == "first":
        return f"lần vựa báo giá{it} đầu tiên {dm(day)}"
    return f"lúc vựa báo giá{it} {dm(day)}"


def expect_days(since: dict, lag: dict | None) -> list[str] | None:
    """[first, last] day the yard may follow = the day the world first passed ±2% since the base + the shortest /
    longest measured lag. None without a cross day or a measured lag (never invented)."""
    cross = since.get("cross_day")
    if not cross or not lag:
        return None
    return [(date.fromisoformat(cross) + timedelta(days=lag[k])).isoformat() for k in ("min", "max")]


def expect_range(since: dict, lag: dict | None) -> str:
    """'vựa có thể đổi khoảng 15/12–18/12 (độ trễ đo từ 2 lần)' (see expect_days). Empty when unknown."""
    days = expect_days(since, lag)
    if not days:
        return ""
    d0, d1 = days
    n = f" (độ trễ đo từ {lag['n']} lần)" if lag.get("n") else ""
    span = dm(d0) if d0 == d1 else f"{dm(d0)}–{dm(d1)}"
    return f"vựa có thể đổi khoảng {span}{n}"


def threshold_gap(pct: float | None, last_day: str, since: dict | None = None) -> str:
    """How far the world move still is from a ↑/↓ call (phase 16), so the user knows whether to look again soon:
    'còn 0,3% nữa là ↓ giảm (so với lúc vựa đổi giá 05/12)'. Empty when unknown or already at/over the threshold."""
    if pct is None:
        return ""
    t, a = config.ALERT_THRESHOLD_PCT, abs(pct)
    if a >= t:
        return ""
    base = f"so với {base_phrase(since or {}, last_day)}"
    if num(a) == "0":
        return f"giá thế giới cần đổi {num(t)}% (tăng hoặc giảm) {base} mới có dự kiến tăng/giảm"
    side = "↑ tăng" if pct > 0 else "↓ giảm"
    gap = num(t - a)
    return (f"chỉ còn dưới 0,1% nữa là {side}" if gap == "0" else f"còn {gap}% nữa là {side}") + f" ({base})"


WEEKDAYS_VN = ("thứ Hai", "thứ Ba", "thứ Tư", "thứ Năm", "thứ Sáu", "thứ Bảy", "Chủ nhật")


def check_morning(today: str, n: int = 1) -> str:
    """The n-th morning after today on which the web can change (config.CHECK_WEEKDAYS). Holidays are not known."""
    d, seen = date.fromisoformat(today), 0
    while seen < n:
        d += timedelta(days=1)
        seen += d.weekday() in config.CHECK_WEEKDAYS
    return d.isoformat()


def sessions_needed(points: list[list], gap: float) -> tuple[int, bool]:
    """Fewest sessions n (1..RECHECK_MAX_SESSIONS) such that >= RECHECK_CHANCE of the stored n-session windows moved
    at least `gap` %. (n, False) when even the longest window rarely does; (1, True) with too little history.
    Only sessions from config.STATS_FROM count."""
    vals = [p[1] for p in _stats_points(points)]
    if len(vals) < config.STRONG_MIN_WINDOWS:
        return 1, True
    for n in range(1, config.RECHECK_MAX_SESSIONS + 1):
        moves = [abs(vals[i] / vals[i - n] - 1) * 100 for i in range(n, len(vals))]
        if sum(m >= gap for m in moves) >= config.RECHECK_CHANCE * len(moves):
            return n, True
    return config.RECHECK_MAX_SESSIONS, False


def recheck(pct: float | None, driver: str, points: list[list], today: str) -> dict:
    """'Nên xem lại' for a group (phase 16): {"day": ISO or None, "when": "sáng thứ Ba 15/12" or "", "text": "<when> — why"}. A suggestion from
    how fast this world price moved in the stored history; a new yard quote resets the mốc anyway."""
    def at(day: str) -> str:
        return f"sáng {WEEKDAYS_VN[date.fromisoformat(day).weekday()]} {dm(day)}"

    if driver == "BRENT_FRED":
        return {"day": None, "when": "", "text": "sau lần EIA ra số Brent tới (theo tuần, thường giữa tuần)"}
    nxt = check_morning(today)
    if pct is None:
        return {"day": nxt, "when": at(nxt), "text": f"{at(nxt)} (đang thiếu giá thế giới)"}
    a = abs(pct)
    if a >= config.ALERT_THRESHOLD_PCT:
        return {"day": nxt, "when": at(nxt), "text": f"{at(nxt)} — đang có tín hiệu, nên xem mỗi sáng"}
    if a >= config.LEAN_PCT:
        return {"day": nxt, "when": at(nxt), "text": f"{at(nxt)} — đã sát ngưỡng {num(config.ALERT_THRESHOLD_PCT)}%"}
    gap = config.ALERT_THRESHOLD_PCT - a
    n, often = sessions_needed(points, gap)
    day = check_morning(today, n)
    if not often:
        why = f"giá thế giới này đổi chậm, ít khi đủ {num(gap)}% trong {n} phiên"
    elif n == 1:
        return {"day": day, "when": at(day), "text": at(day)}
    else:
        why = f"thường cần khoảng {n} phiên thế giới mới đổi thêm {num(gap)}%"
    return {"day": day, "when": at(day), "text": f"{at(day)} — {why}"}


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
    base = since.get("base_day") or last_day
    phrase = base_phrase(since, last_day)
    if since["pct"] is None:
        late = since["reason"].startswith(wm.LATE_REASON)
        if late or since["reason"] == wm.GAP_REASON:
            if driver == "BRENT_FRED":                   # normal: EIA publishes weekly
                return f"chưa đo được: chưa có phiên {label} nào sau {phrase}{BRENT_NOTE}"
            if late:                                     # one session not published yet: say which one (phase 22)
                return f"chưa đo được: {label} {since['reason']}"
            return f"chưa đo được: thiếu giá {label} ngày thường gần đây (có thể lỗi thu thập)"
        return f"chưa đo được: {since['reason']}"
    if since["reason"] == "không có phiên giao dịch nào ở giữa":
        if base == today:
            return f"vựa vừa {'đổi' if since.get('base_kind') == 'change' else 'báo'} giá hôm nay ({dm(base)})"
        return f"chưa có phiên {label} mới từ {phrase}"
    return f"thế giới đổi dưới {num(config.LEAN_PCT)}% từ {phrase}"


def outlook(main: dict, label: str, h: int, today: str, ccy: str = "USD", strong: dict | None = None) -> dict:
    """_outlook + phase 21 note when the world move uses Brent days filled from Yahoo BZ=F (EIA not out yet)."""
    out = _outlook(main, label, h, today, ccy, strong)
    after = main["since_last"].get("filled_after")
    if after:
        out["fill_note"] = f"số sau {dm(after)} tạm tính theo Yahoo BZ=F, EIA chưa ra"
        out["why"] = f"{out['why']} ({out['fill_note']})"
    return out


def _outlook(main: dict, label: str, h: int, today: str, ccy: str = "USD", strong: dict | None = None) -> dict:
    """Direction for the next h days from the main item's world move since its last quote.
    level / level_note: how strong the world move is (strong = this series' "rất mạnh" line)."""
    since, ev, last = main["since_last"], main["evidence"], main["last_day"]
    base = since.get("base_day") or last
    lag, (hits, n_win) = ev["lag"], ev["window_match"]
    p = since["pct"]
    note = fx_note(since.get("pct_src"), since.get("fx_pct"), ccy)
    facts = {"world": "?" if p is None else f"{label} {'→' if num(abs(p)) == '0' else '↑' if p > 0 else '↓'} {num(abs(p))}% từ {dm(base)}",
             "fx": note,
             "lag": f"{lag['min']}–{lag['max']} ngày" if lag else "chưa biết",
             "hist": f"cùng chiều {hits}/{n_win}" if n_win else "chưa có"}
    lv = level(p, strong)
    out = {"dir": 0, "facts": facts, "note": "", "short": "", "quiet": "", "level": lv, "level_label": LEVEL_LABELS[lv],
           "level_note": level_note(p, strong, label), "gap": threshold_gap(p, last, since), "expect": "", "expect_days": None}
    if p is None or abs(p) < config.LEAN_PCT:
        reason = _quiet_reason(since, last, today, label, main["driver"])
        why = (f"Vựa vừa {'đổi' if since.get('base_kind') == 'change' else 'báo'} giá {main['item']} hôm nay ({dm(base)}), chưa có gì để so."
               if reason.startswith("vựa vừa") else reason[0].upper() + reason[1:] + ".")
        return {**out, "bucket": "unknown" if p is None else "quiet",
                "label": LEVEL_LABELS[lv], "quiet": reason, "why": why}
    d = 1 if p > 0 else -1
    word = "tăng" if d > 0 else "giảm"
    vnd_txt = f" theo VND ({note})" if note else ""
    expect = expect_range(since, lag) if abs(p) >= config.ALERT_THRESHOLD_PCT else ""
    out["expect"] = expect
    out["expect_days"] = expect_days(since, lag) if expect else None
    base = f"{label} {word} {num(abs(p))}%{vnd_txt} từ {base_phrase(since, last, main['item'])}."
    lag_txt = (f" Vựa thường đổi sau {lag['min']}–{lag['max']} ngày" + (f" → {expect}." if expect else ".")) if lag \
        else " Chưa biết vựa thường chậm bao lâu."
    hist_txt = f" Trước đây đi cùng chiều thế giới {hits}/{n_win} lần." if n_win else ""
    if abs(p) < config.ALERT_THRESHOLD_PCT:
        note = f"Chưa tới {num(config.ALERT_THRESHOLD_PCT)}%: chỉ đáng để ý nếu thế giới đi tiếp."
        return {**out, "bucket": "lean", "dir": d, "label": LEVEL_LABELS[lv], "short": f"{word} nhẹ",
                "note": note, "why": f"{base} {note}"}
    if lag and h < lag["min"]:
        note = f"{h} ngày có thể chưa đủ để vựa đổi giá."
        return {**out, "bucket": "watch", "dir": d, "label": f"{LEVEL_LABELS[lv]} · ⏱ có thể chưa kịp",
                "short": f"có thể {word}, nhưng vựa thường chậm {facts['lag']}", "note": note,
                "why": f"{base}{lag_txt}{hist_txt} {h} ngày có thể chưa đủ."}
    return {**out, "bucket": "up" if d > 0 else "down", "dir": d,
            "label": LEVEL_LABELS[lv], "short": f"có thể {word}",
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
            "change_pct": round((last[1] / prev[1] - 1) * 100, 2) if prev else None,
            "others": [{k: v for k, v in o.items() if k != "yard"} for o in c.get("others", [])]}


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
    strong = strong_line(world["points"])
    return {"key": key, "name": name, "driver": driver, "world_label": label, "world_unit": world["unit"],
            "main": main["item"], "main_slug": main["slug"], "unit": main["unit"],
            "since": {**{k: main["since_last"].get(k) for k in ("pct", "fx_included", "reason", "pct_src", "fx_pct")},
                      "day": main["since_last"].get("base_day") or main["last_day"],
                      "kind": main["since_last"].get("base_kind"), "last_quote": main["last_day"],
                      "text": base_phrase(main["since_last"], main["last_day"]), "fx_note": fx_note(main["since_last"].get("pct_src"),
                                                                  main["since_last"].get("fx_pct"), ccy)},
            "outlook": {str(h): outlook(main, label, h, today, ccy, strong) for h in signal_log.HORIZONS},
            "recheck": recheck(main["since_last"]["pct"], driver, world["points"], today),
            "strong": strong,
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
