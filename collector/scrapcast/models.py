"""Shared data shapes for ScrapCast.

Every stored price is an Observation that says where it came from (provenance),
so nothing in the data set is ever an unexplained number.
"""
from __future__ import annotations

from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone

# Column order of data/world_prices.csv
OBSERVATION_FIELDS = [
    "series_key", "as_of_date", "value", "unit", "source", "source_url",
    "contract", "prev_value", "fetched_at",
]


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


@dataclass
class Observation:
    series_key: str          # e.g. LME_AL_3M, SHFE_AL, USDVND_VCB_SELL
    as_of_date: str          # trading/quote date of the value, YYYY-MM-DD
    value: float
    unit: str                # USD/t, CNY/t, USD/lb, USD/bbl, VND/USD, VND/CNY, t
    source: str              # westmetall | shfe | vietcombank | fred | yahoo
    source_url: str
    contract: str = ""       # SHFE delivery month, e.g. 2701
    prev_value: float | None = None  # SHFE: previous settlement of the SAME contract
    fetched_at: str = field(default_factory=utc_now_iso)

    def to_row(self) -> dict:
        row = asdict(self)
        row["prev_value"] = "" if self.prev_value is None else self.prev_value
        return row


@dataclass
class FetchLogEntry:
    source: str
    status: str              # OK | FAILED | NO_TRADING
    rows: int = 0
    detail: str = ""         # error message or note
    run_at: str = field(default_factory=utc_now_iso)

    def to_row(self) -> dict:
        return asdict(self)


FETCH_LOG_FIELDS = ["run_at", "source", "status", "rows", "detail"]
