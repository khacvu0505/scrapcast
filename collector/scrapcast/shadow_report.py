"""Background test of other world sources (phase 23): shown in data/evidence.md only, never on the page.

Each item in config.SHADOW_SOURCES is scored with its current source and with every candidate, using the page's own
rule (history.mornings / score_rows; nothing logged, so all sources are recomputed the same way) on the SAME quotes:
a quote where one source has no call is left out for all. Quotes from config.SHADOW_FROM on are the real test; older
ones were used to pick the candidates. The decision rule was fixed before the test started (phase 23 plan).
"""
from __future__ import annotations

from dataclasses import dataclass

from scrapcast import config, history
from scrapcast.evidence_report import ItemEvidence

HORIZONS = (3, 5, 7, 10)
MAIN_HORIZON = 5                 # the candidate must win here ...
SIDE_HORIZONS = (3, 7)           # ... and not lose to the current source here


@dataclass
class Score:
    n: int                       # quotes scored for every source
    right: dict[str, int]        # source -> right calls
    hold: int                    # "giữ giá" would be right
    down: int                    # "luôn giảm" would be right


@dataclass
class ShadowItem:
    item: str
    current: str
    candidates: tuple[str, ...]
    before: dict[int, Score]     # horizon -> quotes before SHADOW_FROM
    test: dict[int, Score]       # horizon -> quotes from SHADOW_FROM on
    changes: int                 # price changes in total
    new_changes: int             # ... of which from SHADOW_FROM on

    @property
    def missing(self) -> tuple[int, int]:
        """(changes still needed in total, new changes still needed); (0, 0) = enough to judge."""
        return (max(0, config.EVIDENCE_TARGETS[0] - self.changes), max(0, config.SHADOW_MIN_NEW - self.new_changes))

    def passes(self, source: str) -> bool | None:
        """Decision rule on the test quotes only; None while there are not enough price changes."""
        if any(self.missing):
            return None
        s = self.test[MAIN_HORIZON]
        return (s.right[source] > max(s.right[self.current], s.hold, s.down)
                and all(self.test[h].right[source] >= self.test[h].right[self.current] for h in SIDE_HORIZONS))


def _score(per_source: dict[str, list[dict]], keep) -> Score:
    """per_source: score_rows() of each source, same yard, so row k is the same quote everywhere."""
    quotes = [q for q in zip(*per_source.values()) if keep(q[0]["day"]) and all(r["status"] == "scored" for r in q)]
    return Score(n=len(quotes), right={s: sum(q[i]["ok"] for q in quotes) for i, s in enumerate(per_source)},
                 hold=sum(q[0]["actual"] == 0 for q in quotes), down=sum(q[0]["actual"] == -1 for q in quotes))


def build_item(ev: ItemEvidence, candidates: tuple[str, ...], rows: dict, today: str) -> ShadowItem:
    crosses = {ev.driver: config.ITEM_DRIVERS[ev.item][1]}         # the current source keeps the page's cross-checks
    calls = {s: history.mornings({"item": ev.item, "driver": s, "crosses": crosses.get(s, ()), "yard": ev.prices},
                                 rows, today, [], None) for s in (ev.driver, *candidates)}
    before, test = {}, {}
    for h in HORIZONS:
        per_source = {s: history.score_rows(ev.prices, c, h) for s, c in calls.items()}
        before[h] = _score(per_source, lambda d: d < config.SHADOW_FROM)
        test[h] = _score(per_source, lambda d: d >= config.SHADOW_FROM)
    return ShadowItem(ev.item, ev.driver, tuple(candidates), before, test, len(ev.events),
                      sum(i.day >= config.SHADOW_FROM for i in ev.events))


def build(evidence: list[ItemEvidence], rows: dict, today: str) -> list[ShadowItem]:
    return [build_item(ev, config.SHADOW_SOURCES[ev.item], rows, today)
            for ev in evidence if ev.item in config.SHADOW_SOURCES and ev.driver]
