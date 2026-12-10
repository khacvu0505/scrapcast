"""Evidence: do yard prices follow world prices?

For each item, every pair of consecutive yard prices is an interval. We compare the yard
change with the world move over the same window (only data known BEFORE each yard day):
  - change event  : |yard change| >= NOISE_FLOOR_PCT
  - direction match: world moved >= MATCH_MIN_WORLD_PCT the same way (since the previous quote)
  - window match   : same test on a fixed window of EVIDENCE_WINDOW_DAYS before the change, which
                     also catches world moves that started before the previous quote (yard lag)
  - lag            : days from the first day the world (window path) crossed the alert threshold
                     to the yard change; only when the window matched
  - rule vs baseline: "predict a move when world >= threshold" vs "always no change"
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, timedelta

from scrapcast import config
from scrapcast import vnd_conversion as conv
from scrapcast import world_moves as wm


def _sign(x: float, floor: float) -> int:
    return 0 if abs(x) < floor else (1 if x > 0 else -1)


@dataclass
class Interval:
    prev_day: str
    day: str
    prev_price: float
    price: float
    change_pct: float
    actual: int                      # -1 / 0 / +1
    world: wm.Move
    cross: dict[str, wm.Move]
    predicted: int | None            # rule prediction, None when world move unknown
    match: bool | None = None        # only for change events
    window: wm.Move | None = None    # world move over the fixed window before the change
    window_match: bool | None = None
    lag_days: int | None = None


@dataclass
class ItemEvidence:
    item: str
    driver: str | None
    prices: list[tuple[str, float]]
    intervals: list[Interval] = field(default_factory=list)
    ratios: list[tuple[str, float]] = field(default_factory=list)   # yard price / driver, both VND per unit

    @property
    def events(self) -> list[Interval]:
        return [i for i in self.intervals if i.actual != 0]

    def match_by_source(self) -> dict[str, tuple[int, int]]:
        """Direction match per world series (driver + cross-checks): which one does the yard follow?"""
        out: dict[str, tuple[int, int]] = {}
        for iv in self.events:
            for name, mv in [(self.driver, iv.world), *iv.cross.items()]:
                ok, n = out.get(name, (0, 0))
                if mv.pct is not None:
                    ok, n = ok + (_sign(mv.pct, config.MATCH_MIN_WORLD_PCT) == iv.actual), n + 1
                out[name] = (ok, n)
        return out

    def score(self, attr: str) -> tuple[int, int]:
        """(correct, measured) for 'match' on events, or 'rule' / 'baseline' on all intervals."""
        if attr in ("match", "window_match"):
            known = [getattr(i, attr) for i in self.events if getattr(i, attr) is not None]
            return sum(known), len(known)
        if attr == "rule":
            known = [i for i in self.intervals if i.predicted is not None]
            return sum(i.predicted == i.actual for i in known), len(known)
        return sum(i.actual == 0 for i in self.intervals), len(self.intervals)   # baseline


def _lag(iv: Interval) -> int | None:
    for day, cum in iv.window.path:
        if _sign(cum, config.ALERT_THRESHOLD_PCT) == iv.actual:
            return (date.fromisoformat(iv.day) - date.fromisoformat(day)).days
    return None


def _ratios(prices, points, rows) -> list[tuple[str, float]]:
    out = []
    for day, price in prices:
        i = wm.last_index_before(points, day)
        if i is None:
            continue
        p = points[i]
        fx = {c: conv.value_on_or_before(wm.store.series(rows, s), p.day) for c, s in wm.FX_SERIES.items()}
        vnd, _ = conv.to_vnd(p.value, p.unit, fx["USD"], fx["CNY"])
        if vnd:
            out.append((day, price * 1000 / vnd))
    return out


def build(item: str, prices: list[tuple[str, float]], rows: dict) -> ItemEvidence:
    driver, crosses = config.ITEM_DRIVERS.get(item, (None, ()))
    ev = ItemEvidence(item, driver, prices)
    if driver is None:
        return ev
    pts = wm.load_points(rows, driver)
    cross_pts = {c: wm.load_points(rows, c) for c in crosses}
    suspect = wm.suspect_days(pts, list(cross_pts.values()))
    chained = driver.startswith("SHFE_")
    for (d0, p0), (d1, p1) in zip(prices, prices[1:]):
        change = (p1 / p0 - 1) * 100
        world = wm.move(pts, d0, d1, chained=chained, suspect=suspect, fx_rows=rows)
        cross = {c: wm.move(cp, d0, d1, chained=c.startswith("SHFE_"), fx_rows=rows) for c, cp in cross_pts.items()}
        predicted = None if world.pct is None else _sign(world.pct, config.ALERT_THRESHOLD_PCT)
        iv = Interval(d0, d1, p0, p1, change, _sign(change, config.NOISE_FLOOR_PCT), world, cross, predicted)
        if iv.actual != 0:
            if world.pct is not None:
                iv.match = _sign(world.pct, config.MATCH_MIN_WORLD_PCT) == iv.actual
            start = (date.fromisoformat(d1) - timedelta(days=config.EVIDENCE_WINDOW_DAYS)).isoformat()
            iv.window = wm.move(pts, start, d1, chained=chained, suspect=suspect, fx_rows=rows)
            if iv.window.pct is not None:
                iv.window_match = _sign(iv.window.pct, config.MATCH_MIN_WORLD_PCT) == iv.actual
                iv.lag_days = _lag(iv) if iv.window_match else None   # lag only means something if the yard followed
        ev.intervals.append(iv)
    ev.ratios = _ratios(prices, pts, rows)
    return ev


def build_all(series: dict[str, list[tuple[str, float]]], rows: dict) -> list[ItemEvidence]:
    order = list(config.ITEM_DRIVERS)
    return [build(item, series[item], rows)
            for item in sorted(series, key=lambda i: (order.index(i) if i in order else len(order), i))]
