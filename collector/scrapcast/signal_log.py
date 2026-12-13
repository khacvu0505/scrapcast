"""Daily signal log (data/signals.csv) and scoring at short horizons (1 / 3 / 5 / 7 / 10 days).

Every day we record what the page shows per item ("world moved X% since the last yard price",
signal -1/0/+1). After h days we check what the yard actually did:
  - no new yard quote in (day, day+h]  -> "no_quote": NOT counted (unchanged and unreported look the same)
  - yard moved >= noise floor the same way as the signal -> correct
  - the "no change" baseline is scored on the same rows, so the signal must beat it to mean anything.
The log starts on the day it is first written; past days are never back-filled, because a recomputed
past would not be what the page actually showed.
"""
from __future__ import annotations

import csv
from datetime import date, timedelta
from pathlib import Path

from scrapcast import config

SIGNALS_FILE = config.DATA_DIR / "signals.csv"
FIELDS = ["date", "item", "driver", "world_pct", "signal", "yard_price", "last_yard_day", "base_day"]   # base_day: phase 18
HORIZONS = (1, 3, 5, 7, 10)   # user 2026-12-10: max 10 days; 1 day ("ngày mai") added 12-11 — 3/5/7/10 unchanged


def load(path: Path = SIGNALS_FILE) -> list[dict]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def record(items: list[dict], today: str, path: Path = SIGNALS_FILE) -> int:
    """Write today's row per item. The FIRST run of the day wins (12-11): a later run the same day (e.g. Run workflow
    in the afternoon, after the yard quoted) only adds items not logged yet — it never overwrites what the page showed
    in the morning. Returns rows written."""
    rows = load(path)
    done = {r["item"] for r in rows if r["date"] == today}
    new = []
    for it in items:
        s = it.get("since_last")
        if not s or it.get("driver") is None or it["item"] in done:
            continue
        new.append({"date": today, "item": it["item"], "driver": it["driver"],
                    "world_pct": "" if s["pct"] is None else s["pct"], "signal": s["signal"],
                    "yard_price": it["last_price"], "last_yard_day": it["last_day"], "base_day": s.get("base_day", "")})
    rows += new
    rows.sort(key=lambda r: (r["date"], r["item"]))
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    with tmp.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    tmp.replace(path)
    return len(new)


def _sign(x: float, floor: float) -> int:
    return 0 if abs(x) < floor else (1 if x > 0 else -1)


def _base_changed(row: dict, yard: list[tuple[str, float]]) -> bool:
    """The Sheet no longer agrees with what the page knew when it logged the row: the base price was
    corrected, or a quote dated between the base day and the signal day was typed in later."""
    base_day, base = row["last_yard_day"], float(row["yard_price"])
    now = dict(yard).get(base_day)
    if now is None or abs(now / base - 1) > 0.001:
        return True
    return any(base_day < d < row["date"] for d, _ in yard)


def outcome(row: dict, yard: list[tuple[str, float]], h: int, today: str) -> dict | None:
    """Result of one logged signal after h days; None if day+h has not been reached yet.
    A quote dated ON the signal day counts: the daily run is at 06:30, before the yard quotes."""
    end = (date.fromisoformat(row["date"]) + timedelta(days=h)).isoformat()
    if end > today:
        return None
    if row["world_pct"] == "":
        return {"h": h, "status": "unknown"}          # the page showed "chưa đo được": nothing to score
    if _base_changed(row, yard):
        return {"h": h, "status": "base_changed"}
    window = [(d, p) for d, p in yard if row["date"] <= d <= end and d > row["last_yard_day"]]
    if not window:
        return {"h": h, "status": "no_quote"}
    change = (window[-1][1] / float(row["yard_price"]) - 1) * 100
    actual = _sign(change, config.NOISE_FLOOR_PCT)
    signal = int(row["signal"])
    return {"h": h, "status": "scored", "yard_change_pct": round(change, 2), "actual": actual,
            "correct": signal == actual, "baseline_correct": actual == 0}


def episodes(rows: list[dict]) -> list[dict]:
    """One row per situation: consecutive days with the same item, base yard day and signal are the
    SAME situation (the page just repeated it). Scoring every day would count one yard move many times."""
    seen: set[tuple[str, str, str]] = set()
    out = []
    for r in sorted(rows, key=lambda r: (r["item"], r["date"])):
        key = (r["item"], r["last_yard_day"], str(r["signal"]))
        if key not in seen:
            seen.add(key)
            out.append(r)                               # the first day the situation appeared
    return out


def score(rows: list[dict], series: dict[str, list[tuple[str, float]]], today: str) -> dict[str, dict]:
    """item -> {h: counts} over EPISODES (not days).
    n / correct / baseline: all scored episodes; signals / signal_hits / signal_baseline: only ±signal
    episodes, with the "no change" baseline on those SAME episodes so the two are comparable."""
    out: dict[str, dict] = {}
    for row in episodes(rows):
        per_h = out.setdefault(row["item"], {h: {"n": 0, "correct": 0, "baseline": 0, "signals": 0,
                                                  "signal_hits": 0, "signal_baseline": 0, "no_quote": 0,
                                                  "excluded": 0} for h in HORIZONS})
        for h in HORIZONS:
            o = outcome(row, series.get(row["item"], []), h, today)
            if o is None:
                continue
            s = per_h[h]
            if o["status"] == "no_quote":
                s["no_quote"] += 1
                continue
            if o["status"] != "scored":                 # unknown world move or changed base
                s["excluded"] += 1
                continue
            s["n"] += 1
            s["correct"] += o["correct"]
            s["baseline"] += o["baseline_correct"]
            if int(row["signal"]) != 0:
                s["signals"] += 1
                s["signal_hits"] += o["correct"]
                s["signal_baseline"] += o["baseline_correct"]
    return out
