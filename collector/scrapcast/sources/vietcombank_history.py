"""Vietcombank exchange rates for ANY past date (JSON API of the bank's own website).

The bank changes its rate several times a day; this API returns the LAST rate of the
requested day. We only ask for days that are over (before today in Vietnam), so every
stored value is that day's final SELL rate and never changes afterwards.
Checked 2026-12-10: works for past dates incl. weekends; robots.txt allows all.
"""
from __future__ import annotations

import json
from datetime import date

from scrapcast import http_client
from scrapcast.models import Observation

URL = "https://www.vietcombank.com.vn/api/exchangerates?date={day}"
CURRENCIES = {"USD": "USDVND_VCB_SELL", "CNY": "CNYVND_VCB_SELL"}


def _rate(value) -> float | None:
    try:
        rate = float(str(value).replace(",", "").strip())
    except (TypeError, ValueError):
        return None                       # "", "-" or missing: the bank gave no rate
    return rate if rate > 0 else None


def parse(raw: str, day: date, url: str = "") -> list[Observation]:
    data = json.loads(raw)
    # Never store another day's rate under the requested date.
    if str(data.get("Date", ""))[:10] != day.isoformat():
        raise ValueError(f"vietcombank: response is for {data.get('Date')!r}, asked for {day}")
    out: list[Observation] = []
    for row in data.get("Data") or []:
        code = str(row.get("currencyCode", "")).strip()
        rate = _rate(row.get("sell"))
        if code in CURRENCIES and rate is not None:
            out.append(Observation(CURRENCIES[code], day.isoformat(), rate, f"VND/{code}", "vietcombank", url))
    return out


def fetch(day: date) -> list[Observation]:
    url = URL.format(day=day.isoformat())
    return parse(http_client.get(url).text, day, url)
