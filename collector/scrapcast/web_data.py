"""Data contract for the Next.js web app: data/site-data.json (schema_version 3).

Python computes every number (moves, signals, evidence); the web app only displays.
On top of the card data from site_data.build() it adds:
  - world_series: full history per world series (SHFE chained across contract rolls),
    shared by all items so aluminium history is not repeated 7 times;
  - per item: slug, yard prices, cross-check keys, and the evidence intervals table.
"""
from __future__ import annotations

import json
import re
import unicodedata
from datetime import date, timedelta
from pathlib import Path

from scrapcast import config, evidence_report, group_data, history, signal_log, site_data
from scrapcast import world_moves as wm

SCHEMA_VERSION = 4          # 2: + market, signals, horizon_scores · 3: + groups · 4: + groups[].history, strong (+ optional items[].others, phase 15)
RECENT_SIGNALS = 30
HISTORY_DAYS = 400
WEB_DATA_FILE = config.DATA_DIR / "site-data.json"


def slugify(name: str) -> str:
    """'Đồng mô tơ' -> 'dong-mo-to' (ASCII, URL-safe)."""
    text = unicodedata.normalize("NFKD", name.replace("Đ", "D").replace("đ", "d"))
    text = "".join(c for c in text if not unicodedata.combining(c)).lower()
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-") or "item"


def _world_series(rows: dict, today: date, first_yard_day: str | None) -> dict:
    # Keep enough history for the "Tất cả" chart range: back to 2 weeks before the first yard price.
    since = (today - timedelta(days=HISTORY_DAYS)).isoformat()
    if first_yard_day:
        since = min(since, (date.fromisoformat(first_yard_day) - timedelta(days=14)).isoformat())
    keys = sorted({k for driver, crosses in config.ITEM_DRIVERS.values() for k in (driver, *crosses)})
    out = {}
    for key in keys:
        pts = [p for p in wm.load_points(rows, key) if p.day >= since]
        if not pts:
            continue
        values = site_data._chained_levels(pts) if key.startswith("SHFE_") else [(p.day, p.value) for p in pts]
        out[key] = {"label": config.SERIES_LABELS.get(key, key), "unit": pts[-1].unit,
                    "chained": key.startswith("SHFE_"), "points": [[d, round(v, 4)] for d, v in values]}
    return out


def _intervals(ev: evidence_report.ItemEvidence) -> list[dict]:
    rnd = lambda x: None if x is None else round(x, 2)   # noqa: E731
    return [{"prev_day": i.prev_day, "day": i.day, "prev_price": i.prev_price, "price": i.price,
             "change_pct": rnd(i.change_pct), "world_pct": rnd(i.world.pct), "world_reason": i.world.reason,
             "fx_included": i.world.fx_included, "window_pct": rnd(i.window.pct) if i.window else None,
             "match": i.match, "window_match": i.window_match, "lag_days": i.lag_days}
            for i in ev.intervals]


DAILY_SESSIONS = 10          # phase 19: mini chart on the sources page


def used_for(key: str) -> dict[str, list[str]]:
    """Which item groups use this world series: as their main driver, or only to cross-check (config.ITEM_DRIVERS)."""
    main, check = [], []
    for _, name, items in config.ITEM_GROUPS:
        drivers = [config.ITEM_DRIVERS[i] for i in items if i in config.ITEM_DRIVERS]
        if any(d[0] == key for d in drivers):
            main.append(name)
        elif any(key in d[1] for d in drivers):
            check.append(name)
    return {"main": main, "check": check}


def _market(world: dict, rows: dict) -> list[dict]:
    """Latest value + % move over the last 3/5/7/10 data points ("phiên") per world series.
    Uses world_moves.move — the same tested logic as the evidence: SHFE chained within a contract,
    a missing trading day -> None instead of a wrong number, FX included when both rates exist."""
    out = []
    for key, s in world.items():
        raw = wm.load_points(rows, key)
        if not raw:
            continue
        after = lambda d: (date.fromisoformat(d) + timedelta(days=1)).isoformat()   # noqa: E731
        moves, fx_all = {}, True
        for n in signal_log.HORIZONS:
            if len(raw) <= n:
                moves[str(n)] = None
                continue
            m = wm.move(raw, after(raw[-1 - n].day), after(raw[-1].day),
                        chained=key.startswith("SHFE_"), fx_rows=rows)
            moves[str(n)] = None if m.pct is None else round(m.pct, 2)
            fx_all = fx_all and (m.pct is None or m.fx_included)
        # phase 19: each of the last DAILY_SESSIONS sessions vs the one before (same rule as moves; gap -> None)
        daily = []
        for i in range(max(1, len(raw) - DAILY_SESSIONS), len(raw)):
            m = wm.move(raw, after(raw[i - 1].day), after(raw[i].day), chained=key.startswith("SHFE_"), fx_rows=rows)
            daily.append({"day": raw[i].day, "pct": None if m.pct is None else round(m.pct, 2)})
        out.append({"key": key, "label": s["label"], "unit": raw[-1].unit, "day": raw[-1].day,
                    "value": raw[-1].value, "moves": moves, "fx_included": fx_all, "used_for": used_for(key),
                    "daily": daily})
    return out


def _signals(item: str, logged: list[dict], yard: list[tuple[str, float]], today: str) -> list[dict]:
    rows = [r for r in logged if r["item"] == item][-RECENT_SIGNALS:]
    return [{"date": r["date"], "world_pct": None if r["world_pct"] == "" else float(r["world_pct"]),
             "signal": int(r["signal"]), "yard_price": float(r["yard_price"]),
             "outcomes": {str(h): signal_log.outcome(r, yard, h, today) for h in signal_log.HORIZONS}}
            for r in reversed(rows)]


def _others(item: str, others: dict[str, dict[str, list[tuple[str, float]]]] | None) -> list[dict]:
    """Other yards' quotes for one item (phase 15): last price + change vs THAT yard's own previous quote."""
    out = []
    for label, by_item in sorted((others or {}).items()):
        pts = by_item.get(item)
        if not pts:
            continue
        (day, price), prev = pts[-1], (pts[-2] if len(pts) > 1 else None)
        out.append({"source": label, "last_day": day, "last_price": price,
                    "prev_day": prev[0] if prev else None, "prev_price": prev[1] if prev else None,
                    "change_pct": round((price / prev[1] - 1) * 100, 2) if prev else None,
                    "yard": [[d, p] for d, p in pts]})
    return out


def build(series: dict[str, list[tuple[str, float]]], problems: list[str], rows: dict,
          log_path: Path, now=None, signals_path: Path = signal_log.SIGNALS_FILE,
          others: dict[str, dict[str, list[tuple[str, float]]]] | None = None) -> dict:
    data = site_data.build(series, problems, rows, log_path, now)
    today = date.fromisoformat(data["today"])
    evidence = {ev.item: ev for ev in evidence_report.build_all(series, rows)}
    logged = signal_log.load(signals_path)
    scores = signal_log.score(logged, series, data["today"])
    slugs: set[str] = set()
    for card in data["items"]:
        slug = slugify(card["item"])
        while slug in slugs:                       # two Sheet names mapping to one slug
            slug += "-2"
        slugs.add(slug)
        ev = evidence[card["item"]]
        card.pop("chart", None)                    # the web app draws from world_series + yard
        card.update(slug=slug, yard=[[d, p] for d, p in ev.prices],
                    crosses=list(config.ITEM_DRIVERS.get(card["item"], (None, ()))[1]),
                    intervals=_intervals(ev),
                    signals=_signals(card["item"], logged, ev.prices, data["today"]),
                    horizon_scores={str(h): v for h, v in scores.get(card["item"], {}).items()},
                    others=_others(card["item"], others))
    data["schema_version"] = SCHEMA_VERSION
    data["horizons"] = list(signal_log.HORIZONS)
    first_yard = min((p[0][0] for p in series.values() if p), default=None)
    data["world_series"] = _world_series(rows, today, first_yard)
    data["market"] = _market(data["world_series"], rows)
    data["lean_pct"] = config.LEAN_PCT
    data["groups"] = group_data.build(data["items"], data["world_series"], rows, data["today"])
    cards = {c["item"]: c for c in data["items"]}
    for g in data["groups"]:                       # phase 13: past calls of the main item, scored per horizon
        g["history"] = history.build(cards[g["main"]], data["world_series"][g["driver"]], rows, data["today"],
                                     logged, g["strong"])
    return data


def write(data: dict, path: Path = WEB_DATA_FILE) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":")), encoding="utf-8")
    tmp.replace(path)
    return path
