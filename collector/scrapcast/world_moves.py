"""How much did a world price move between two dates?

- SHFE: chain daily returns value/prev_value inside the SAME contract, so a contract
  roll (2701 -> 2702, ~2% apart) never looks like a price move. A missing trading day
  breaks the chain -> None. A roll is only accepted right after the previous weekday.
- Other series are continuous: plain ratio.
- No new data across a weekday = collector gap -> None (never "flat"). Days the market was officially
  closed (config.MARKET_HOLIDAYS, phase 22) count like a weekend, also for the MAX_STALE_DAYS limit.
- A day with an unconfirmed spike (SUSPECT) inside the window -> None.
- FX (VND) is applied to the whole path when every day has a rate <= 7 days old;
  otherwise the move stays in the source currency and says so (fx_included=False).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, timedelta
from statistics import pstdev

from scrapcast import config
from scrapcast import vnd_conversion as conv
from scrapcast import world_price_store as store

MAX_STALE_DAYS = 5          # newest usable value may be at most this many days before the date asked
                            # (days the market was closed are not counted)
SUSPECT_SIGMA = 4.0
SUSPECT_MIN_HISTORY = 20
GAP_REASON = "không có dữ liệu thế giới mới trong ngày thường (collector gap?)"
LATE_REASON = "chưa có giá phiên"          # + " dd/mm (nguồn ra chậm)": exactly one session missing (phase 22)
FX_SERIES = {"USD": "USDVND_VCB_SELL", "CNY": "CNYVND_VCB_SELL"}


@dataclass
class Point:
    day: str
    value: float
    prev: float | None = None      # SHFE: previous settlement of the same contract
    contract: str = ""
    unit: str = ""
    market: str = ""               # key of config.MARKET_HOLIDAYS ("LME"); "" = no holiday list


@dataclass
class Move:
    pct: float | None                                    # None = unknown (see reason)
    path: list[tuple[str, float]] = field(default_factory=list)   # (day, cumulative %) after base
    fx_included: bool = False
    reason: str = ""


def load_points(rows: dict, series_key: str) -> list[Point]:
    pts, market = [], series_key.split("_")[0]
    for (key, day), r in rows.items():
        if key == series_key:
            prev = float(r["prev_value"]) if r.get("prev_value") not in (None, "") else None
            pts.append(Point(day, float(r["value"]), prev, r.get("contract", ""), r.get("unit", ""), market))
    return sorted(pts, key=lambda p: p.day)


def _days(a: str, b: str) -> int:
    return (date.fromisoformat(b) - date.fromisoformat(a)).days


def _closed(market: str) -> frozenset[str]:
    return config.MARKET_HOLIDAYS.get(market, frozenset())


def _sessions_between(a: str, b: str, market: str = "") -> list[str]:
    """Days strictly between two dates on which the market should have traded: Mon-Fri minus its holidays."""
    d0 = date.fromisoformat(a)
    days = (d0 + timedelta(days=i) for i in range(1, _days(a, b)))
    return [d.isoformat() for d in days if d.weekday() < 5 and d.isoformat() not in _closed(market)]


def last_index_before(points: list[Point], day: str) -> int | None:
    """Index of the latest point strictly before `day` (what was known before that day)."""
    idx = None
    for i, p in enumerate(points):
        if p.day < day:
            idx = i
    if idx is None:
        return None
    last = points[idx]
    closed = sum(last.day < d < day for d in _closed(last.market))
    return None if _days(last.day, day) - closed > MAX_STALE_DAYS else idx


def _returns(points: list[Point]) -> dict[str, float]:
    """1-day returns; SHFE uses its same-contract previous settlement (rolls are not moves)."""
    out = {}
    for before, p in zip(points, points[1:]):
        out[p.day] = p.value / p.prev - 1 if p.prev else p.value / before.value - 1
    return out


def suspect_days(points: list[Point], crosses: list[list[Point]]) -> set[str]:
    """Days with a 1-day move > 4 sigma that no cross-check series confirms.
    With no cross-check series configured nothing can be flagged."""
    if not crosses:
        return set()
    cross_rets = [_returns(c) for c in crosses]
    rets = list(_returns(points).items())
    out = set()
    for i, (day, r) in enumerate(rets):
        hist = [x for _, x in rets[max(0, i - 60):i]]
        if len(hist) < SUSPECT_MIN_HISTORY or pstdev(hist) == 0 or abs(r) <= SUSPECT_SIGMA * pstdev(hist):
            continue
        seen = [c[day] for c in cross_rets if day in c]
        if not any(c * r > 0 and abs(c) >= abs(r) / 4 for c in seen):
            out.add(day)              # contradicted, or no cross data that day: unconfirmed
    return out


def _path(points: list[Point], base: int, end: int, chained: bool) -> tuple[list[tuple[str, float]], str]:
    path, ratio = [], 1.0
    for i in range(base + 1, end + 1):
        p, before = points[i], points[i - 1]
        if chained:
            if p.prev is None:
                return [], f"{p.day}: thiếu giá thanh toán phiên trước"
            if p.contract == before.contract:
                if abs(p.prev - before.value) > 1e-6 * max(1.0, before.value):
                    return [], f"thiếu phiên giao dịch trước {p.day} (gap)"
            elif _sessions_between(before.day, p.day, p.market):
                return [], f"đổi hợp đồng (roll) ngày {p.day} sau một phiên bị thiếu"
            ratio *= p.value / p.prev
        else:
            ratio = p.value / points[base].value
        path.append((p.day, (ratio - 1) * 100))
    return path, ""


def _in_vnd(path, base_day: str, currency: str, fx_rows: dict | None):
    """Convert a cumulative path to VND terms; None if any day lacks a recent FX rate."""
    if fx_rows is None or currency not in FX_SERIES:
        return None
    fx = store.series(fx_rows, FX_SERIES[currency])
    f0 = conv.value_on_or_before(fx, base_day)
    out = []
    for day, cum in path:
        f1 = conv.value_on_or_before(fx, day)
        if not (f0 and f1):
            return None
        out.append((day, ((1 + cum / 100) * f1 / f0 - 1) * 100))
    return out


def move(points: list[Point], from_day: str, to_day: str, *, chained: bool = False,
         suspect: set[str] | None = None, fx_rows: dict | None = None) -> Move:
    """World move from what was known before `from_day` to what was known before `to_day`."""
    base, end = last_index_before(points, from_day), last_index_before(points, to_day)
    if base is None or end is None:
        return Move(None, reason="thiếu dữ liệu thế giới gần các ngày này")
    if end <= base:
        missed = _sessions_between(points[base].day, to_day, points[base].market)
        if len(missed) == 1:
            return Move(None, reason=f"{LATE_REASON} {missed[0][8:10]}/{missed[0][5:7]} (nguồn ra chậm)")
        if missed:
            return Move(None, reason=GAP_REASON)
        # No new session: FX is read on session days, so the VND move is 0% too (when a rate exists).
        fx = _in_vnd([(points[base].day, 0.0)], points[base].day, points[base].unit.split("/")[0], fx_rows)
        return Move(0.0, fx_included=fx is not None, reason="không có phiên giao dịch nào ở giữa")
    bad = sorted(d for d in (suspect or set()) if points[base].day < d <= points[end].day)
    if bad:
        return Move(None, reason=f"giá bất thường chưa xác nhận ngày {', '.join(bad)}")
    path, reason = _path(points, base, end, chained)
    if not path:
        return Move(None, reason=reason)
    vnd = _in_vnd(path, points[base].day, points[end].unit.split("/")[0], fx_rows)
    if vnd:
        return Move(vnd[-1][1], vnd, True)
    return Move(path[-1][1], path, False)
