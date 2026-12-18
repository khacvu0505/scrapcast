"""Phase 21: fill the FRED Brent gap with Yahoo BZ=F % moves (in memory only).

FRED (EIA spot) arrives in weekly batches, so for several mornings the Nhớt group had no session after its
base and showed "?". Yahoo BZ=F (stored daily since phase 10) is ~1 day behind. After FRED's last day we add
temporary FRED points = FRED last value x (BZ=F that day / BZ=F on FRED's last day). Only BZ=F's % move is
used, never its level (futures vs spot differ ~10%). Real FRED days always win: a day FRED has is never filled.
The CSV is never changed; the next run rebuilds the fill from whatever FRED has by then.
"""
from __future__ import annotations

from datetime import date

FRED, YAHOO = "BRENT_FRED", "BRENT_YAHOO"
FILL_SOURCE = "yahoo-fill"
MAX_ANCHOR_DAYS = 3      # BZ=F anchor may be at most this many days before FRED's last day


def _series(rows: dict, key: str) -> list[tuple[str, float]]:
    return sorted((day, float(r["value"])) for (k, day), r in rows.items() if k == key)


def extend(rows: dict) -> dict:
    """Return rows plus temporary BRENT_FRED points after FRED's last day (the input dict is not changed)."""
    fred, bz = _series(rows, FRED), _series(rows, YAHOO)
    if not fred or not bz:
        return rows
    last_day, last_value = fred[-1]
    anchor = next(((d, v) for d, v in reversed(bz) if d <= last_day), None)
    if anchor is None or (date.fromisoformat(last_day) - date.fromisoformat(anchor[0])).days > MAX_ANCHOR_DAYS:
        return rows
    template = rows[(FRED, last_day)]
    out = dict(rows)
    for day, value in bz:
        if day > last_day:
            out[(FRED, day)] = {**template, "as_of_date": day, "value": f"{last_value * value / anchor[1]:.4f}",
                                "source": FILL_SOURCE, "source_url": rows[(YAHOO, day)].get("source_url", ""),
                                "prev_value": "", "fetched_at": rows[(YAHOO, day)].get("fetched_at", "")}
    return out


def filled_after(rows: dict, key: str, days: list[str]) -> str | None:
    """FRED's last real day when series `key` is Brent FRED and any of `days` is a filled point, else None."""
    if key != FRED or not any(rows.get((FRED, d), {}).get("source") == FILL_SOURCE for d in days):
        return None
    real = [d for (k, d), r in rows.items() if k == FRED and r.get("source") != FILL_SOURCE]
    return max(real) if real else None
