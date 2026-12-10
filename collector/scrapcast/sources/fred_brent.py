"""Brent crude spot price (FRED series DCOILBRENTEU, source: US EIA). Daily, 1-2 day lag.
Driver for used oil (nhớt). Yahoo BZ=F futures disagreed by ~10% on 2026-12-10, so
FRED is the primary source."""
from __future__ import annotations

import csv
import io

from scrapcast import http_client
from scrapcast.models import Observation

SERIES_ID = "DCOILBRENTEU"
URL = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={SERIES_ID}"


def parse(raw: str, url: str = URL, since: str | None = None) -> list[Observation]:
    """since: optional YYYY-MM-DD lower bound to avoid storing 40 years of history."""
    out: list[Observation] = []
    for row in csv.DictReader(io.StringIO(raw)):
        day = (row.get("observation_date") or row.get("DATE") or "").strip()
        value = (row.get(SERIES_ID) or "").strip()
        if not day or value in ("", "."):
            continue  # FRED marks holidays with "." or empty
        if since and day < since:
            continue
        out.append(Observation("BRENT_FRED", day, float(value), "USD/bbl", "fred", url))
    return out


def fetch(since: str | None = None) -> list[Observation]:
    return parse(http_client.get(URL, timeout=60).text, URL, since)
