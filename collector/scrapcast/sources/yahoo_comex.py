"""Futures via Yahoo's chart API. UNOFFICIAL — cross-check only, never the primary driver.
HG=F copper (COMEX) is quoted in USD per pound, ALI=F aluminium (COMEX) in USD/t.
BZ=F Brent (NYMEX) in USD/bbl: stored as data only (phase 10, O8) — its level differs ~6–12% from
FRED/EIA spot, so only % moves may ever be compared."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from scrapcast import http_client
from scrapcast.models import Observation

URL = "https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?range={range}&interval=1d"
SYMBOLS = {"HG=F": ("COMEX_HG", "USD/lb"), "ALI=F": ("COMEX_ALI", "USD/t"), "BZ=F": ("BRENT_YAHOO", "USD/bbl")}


def _local_date(ts: int, tz: ZoneInfo) -> str:
    """Bar date in the exchange's own time zone. Uses the real zone (not today's fixed
    offset) so summer-time bars are not shifted to the previous day."""
    return datetime.fromtimestamp(ts, timezone.utc).astimezone(tz).date().isoformat()


def _unfinished_day(meta: dict, tz: ZoneInfo) -> str | None:
    """Exchange date whose session is still open (its bar is intraday, not a close)."""
    regular = (meta.get("currentTradingPeriod") or {}).get("regular") or {}
    last_trade = meta.get("regularMarketTime")
    if regular.get("end") and last_trade and last_trade < regular["end"]:
        return _local_date(regular["end"], tz)
    return None


def parse(raw: str, symbol: str, url: str = "") -> list[Observation]:
    series_key, unit = SYMBOLS[symbol]
    result = json.loads(raw)["chart"]["result"][0]
    meta = result["meta"]
    tz = ZoneInfo(meta.get("exchangeTimezoneName") or "America/New_York")
    skip_day = _unfinished_day(meta, tz)
    closes = result["indicators"]["quote"][0]["close"]
    out: list[Observation] = []
    for ts, close in zip(result.get("timestamp", []), closes):
        day = _local_date(ts, tz)
        if close is None or day == skip_day:
            continue
        out.append(Observation(series_key, day, round(float(close), 4), unit, "yahoo", url))
    return out


def fetch(symbol: str, range_: str = "5d") -> list[Observation]:
    url = URL.format(symbol=symbol, range=range_)
    return parse(http_client.get(url, browser_ua=True).text, symbol, url)
