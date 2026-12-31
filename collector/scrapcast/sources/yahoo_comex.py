"""Futures via Yahoo's chart API. UNOFFICIAL — cross-check only, never the primary driver.
HG=F copper (COMEX) is quoted in USD per pound, ALI=F aluminium (COMEX) in USD/t.
BZ=F Brent (NYMEX) in USD/bbl: stored as data only (phase 10, O8) — its level differs ~6–12% from
FRED/EIA spot, so only % moves may ever be compared."""
from __future__ import annotations

import json
import time
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from scrapcast import http_client
from scrapcast.models import Observation

URL = "https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?range={range}&interval=1d"
# Yahoo dropped "5d" for these futures on 2026-12-30/31 (reply without prices; meta.validRanges starts at "1mo").
DAILY_RANGE = "1mo"
SYMBOLS = {"HG=F": ("COMEX_HG", "USD/lb"), "ALI=F": ("COMEX_ALI", "USD/t"), "BZ=F": ("BRENT_YAHOO", "USD/bbl")}


def _local_date(ts: int, tz: ZoneInfo) -> str:
    """Bar date in the exchange's own time zone. Uses the real zone (not today's fixed
    offset) so summer-time bars are not shifted to the previous day."""
    return datetime.fromtimestamp(ts, timezone.utc).astimezone(tz).date().isoformat()


def _unfinished_day(meta: dict, tz: ZoneInfo, now: float) -> str | None:
    """Exchange date whose session is still open (its bar is intraday, not a close).
    Yahoo keeps the last period in `currentTradingPeriod` after it ends (all weekend long),
    so a period whose end has already passed at `now` is finished, whatever the last trade time."""
    regular = (meta.get("currentTradingPeriod") or {}).get("regular") or {}
    last_trade = meta.get("regularMarketTime")
    end = regular.get("end")
    if end and last_trade and last_trade < end and now < end:
        return _local_date(end, tz)
    return None


def parse(raw: str, symbol: str, url: str = "", now: float | None = None) -> list[Observation]:
    """`now` (Unix seconds, default: the real clock) is when the reply was fetched."""
    series_key, unit = SYMBOLS[symbol]
    result = json.loads(raw)["chart"]["result"][0]
    meta = result["meta"]
    tz = ZoneInfo(meta.get("exchangeTimezoneName") or "America/New_York")
    skip_day = _unfinished_day(meta, tz, time.time() if now is None else now)
    closes = result["indicators"]["quote"][0]["close"]
    out: list[Observation] = []
    for ts, close in zip(result.get("timestamp", []), closes):
        day = _local_date(ts, tz)
        if close is None or day == skip_day:
            continue
        out.append(Observation(series_key, day, round(float(close), 4), unit, "yahoo", url))
    return out


def fetch(symbol: str, range_: str = DAILY_RANGE) -> list[Observation]:
    url = URL.format(symbol=symbol, range=range_)
    return parse(http_client.get(url, browser_ua=True).text, symbol, url)
