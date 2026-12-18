"""Data behind the price dashboard page (one card + one chart per yard item).

Reuses evidence_report and world_moves, so the web page and data/evidence.md always agree.
Charts are indexed to 100 at the first yard date so yard (VND/kg) and world (USD/t, CNY/t)
can share one axis. Nothing is guessed: unknown moves stay None with a reason.
"""
from __future__ import annotations

import csv
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from statistics import median
from zoneinfo import ZoneInfo

from scrapcast import brent_fill, config, evidence_report
from scrapcast import vnd_conversion as conv
from scrapcast import world_moves as wm
from scrapcast import world_price_store as store

VN_TZ = ZoneInfo("Asia/Ho_Chi_Minh")
CHART_LEAD_DAYS = 14          # show world prices from 2 weeks before the first yard price
FRESH_HOURS, LATE_HOURS = 36, 96


def _indexed(points: list[tuple[str, float]], start_day: str) -> list[tuple[str, float]]:
    """Index a series to 100 at its last value on/before start_day (or its first value)."""
    if not points:
        return []
    base = next((v for d, v in reversed(points) if d <= start_day), points[0][1])
    return [(d, round(v / base * 100, 2)) for d, v in points]


def _chained_levels(points: list[wm.Point]) -> list[tuple[str, float]]:
    """SHFE: a continuous level built from same-contract daily returns (value / prev), so a
    contract roll is not drawn as a jump. Back-adjusted: the LAST point equals the real latest
    settlement (older points are scaled), so the price shown "now" is real. Chart only — card
    numbers use the strict world_moves."""
    if not points:
        return []
    level, out = points[0].value, [(points[0].day, points[0].value)]
    for p in points[1:]:
        if p.prev:
            level *= p.value / p.prev
        out.append((p.day, level))
    k = points[-1].value / out[-1][1] if out[-1][1] else 1.0
    return [(d, v * k) for d, v in out]


def _chart(ev: evidence_report.ItemEvidence, rows: dict) -> dict:
    first = ev.prices[0][0]
    since = (date.fromisoformat(first) - timedelta(days=CHART_LEAD_DAYS)).isoformat()
    _, crosses = config.ITEM_DRIVERS[ev.item]
    world = {}
    for key in (ev.driver, *crosses):
        series = [p for p in wm.load_points(rows, key) if p.day >= since]
        pts = _chained_levels(series) if key.startswith("SHFE_") else [(p.day, p.value) for p in series]
        # Only series that existed by the first yard date share the same "100" base;
        # a series starting later would be indexed to another day and mislead the eye.
        if pts and pts[0][0] <= first:
            world[key] = _indexed(pts, first)
    return {"yard": _indexed(ev.prices, first), "world": world}


def base_day(yard: list, day: str) -> tuple[str, str]:
    """Where the world move shown on morning `day` is measured from (phase 18), given the yard quotes known then
    (oldest first, at least one): the day the yard moved to its current price — repeat quotes within
    NOISE_FLOOR_PCT do not count as a change — but never more than BASE_MAX_DAYS before `day`.
    Returns (base day, kind): "change" (last real change), "first" (never changed since the first quote), "cap"."""
    last = yard[-1][1]
    j = len(yard) - 1
    while j > 0 and abs(yard[j - 1][1] / last - 1) * 100 < config.NOISE_FLOOR_PCT:
        j -= 1
    since, kind = yard[j][0], ("change" if j > 0 else "first")
    cap = (date.fromisoformat(day) - timedelta(days=config.BASE_MAX_DAYS)).isoformat()
    return (cap, "cap") if since < cap else (since, kind)


def _cross_day(m: wm.Move, pct: float | None) -> str | None:
    """First session on which the cumulative world move since the base reached ±ALERT_THRESHOLD_PCT the same way
    as now (start of the yard's lag clock); None when there is no ↑/↓ call."""
    if pct is None or abs(pct) < config.ALERT_THRESHOLD_PCT:
        return None
    sign = 1 if pct > 0 else -1
    return next((d for d, cum in m.path if cum * sign >= config.ALERT_THRESHOLD_PCT), None)


def _since_last_price(ev: evidence_report.ItemEvidence, rows: dict, today: date) -> dict:
    """World move from the yard's last price change (max BASE_MAX_DAYS back, phase 18) to now."""
    last_day, kind = base_day(ev.prices, today.isoformat())
    pts = wm.load_points(rows, ev.driver)
    cross = [wm.load_points(rows, c) for c in config.ITEM_DRIVERS[ev.item][1]]
    # Up to what was known before today: today's session has not closed yet, so a price
    # posted today has simply had no new world data — not a collector gap.
    args = dict(chained=ev.driver.startswith("SHFE_"), suspect=wm.suspect_days(pts, cross))
    m = wm.move(pts, last_day, today.isoformat(), fx_rows=rows, **args)
    pct = None if m.pct is None else round(m.pct, 1)      # the page shows 1 decimal: decide on that
    signal = 0 if pct is None or abs(pct) < config.ALERT_THRESHOLD_PCT else (1 if pct > 0 else -1)
    src, fx = split_fx(m, wm.move(pts, last_day, today.isoformat(), **args))
    b = wm.last_index_before(pts, last_day)
    used = ([pts[b].day] if b is not None else []) + [d for d, _ in m.path]
    return {"pct": pct, "fx_included": m.fx_included, "reason": m.reason, "signal": signal,
            "base_day": last_day, "base_kind": kind, "cross_day": _cross_day(m, pct),
            "filled_after": None if pct is None else brent_fill.filled_after(rows, ev.driver, used),   # phase 21
            "pct_src": src, "fx_pct": fx, "latest": _latest(pts[-1], rows) if pts else None}


def split_fx(vnd: wm.Move, src: wm.Move) -> tuple[float | None, float | None]:
    """The same world move in the series' own currency (USD/CNY) and the exchange-rate part, so the page
    can show "USD −8,2% · tỷ giá +1,3% → −7,0% theo VND". Exact: (1 + vnd) = (1 + src) * (1 + fx).
    (None, None) when the move is not in VND or unknown."""
    if not vnd.fx_included or vnd.pct is None or src.pct is None:
        return None, None
    fx = ((1 + vnd.pct / 100) / (1 + src.pct / 100) - 1) * 100
    return round(src.pct, 2), round(fx, 2)


def _latest(p: wm.Point, rows: dict) -> dict:
    """Latest world value, plus its VND equivalent when a recent FX rate exists."""
    fx = {c: conv.value_on_or_before(store.series(rows, s), p.day) for c, s in wm.FX_SERIES.items()}
    vnd, _ = conv.to_vnd(p.value, p.unit, fx["USD"], fx["CNY"]) if p.unit else (None, "")
    return {"day": p.day, "value": p.value, "unit": p.unit, "vnd": None if vnd is None else round(vnd)}


def _evidence(ev: evidence_report.ItemEvidence) -> dict:
    lags = [i.lag_days for i in ev.events if i.lag_days is not None]
    return {"changes": len(ev.events), "targets": list(config.EVIDENCE_TARGETS),
            "match": list(ev.score("match")), "window_match": list(ev.score("window_match")),
            "lag": None if not lags else {"median": median(lags), "min": min(lags), "max": max(lags), "n": len(lags)},
            "by_source": {k: list(v) for k, v in ev.match_by_source().items()}}


DAILY_SOURCES = ("shfe", "vietcombank")


def source_status(log_path: Path, now: datetime) -> list[dict]:
    """Latest run per source (SHFE days grouped) with fresh / late / failed."""
    if not log_path.exists():
        return []
    latest: dict[str, dict] = {}
    with log_path.open(encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            # one fetch per day ("shfe:2026-12-18", "vietcombank:2026-12-18") -> one row per source
            name = r["source"].split(":")[0] if r["source"].startswith(DAILY_SOURCES) else r["source"]
            if r["status"] in ("SKIPPED", "NO_TRADING") and name in latest:
                continue                                   # keep the last real fetch result
            latest[name] = r
    out = []
    for name, r in sorted(latest.items()):
        age_h = (now - datetime.fromisoformat(r["run_at"])).total_seconds() / 3600
        state = ("failed" if r["status"] in ("FAILED", "PARTIAL")
                 else "fresh" if age_h <= FRESH_HOURS else "late")
        out.append({"source": name, "status": r["status"], "run_at": r["run_at"],
                    "state": state if age_h <= LATE_HOURS or state == "failed" else "failed"})
    return out


def build(series: dict[str, list[tuple[str, float]]], problems: list[str], rows: dict,
          log_path: Path, now: datetime | None = None) -> dict:
    now = now or datetime.now(timezone.utc)
    today = now.astimezone(VN_TZ).date()
    items = []
    for ev in evidence_report.build_all(series, rows):
        card = {"item": ev.item, "driver": ev.driver,
                "unit": "nghìn đ/lít" if ev.item == "Nhớt" else "nghìn đ/kg",
                "last_price": ev.prices[-1][1], "last_day": ev.prices[-1][0], "n_prices": len(ev.prices)}
        if ev.driver:
            card.update(since_last=_since_last_price(ev, rows, today), evidence=_evidence(ev), chart=_chart(ev, rows))
        items.append(card)
    # Public page: only the COUNT of skipped Sheet rows, never their raw content.
    return {"generated_at": now.astimezone(VN_TZ).strftime("%Y-%m-%d %H:%M"), "today": today.isoformat(),
            "threshold_pct": config.ALERT_THRESHOLD_PCT, "items": items,
            "sources": source_status(log_path, now), "skipped_count": len(problems)}
