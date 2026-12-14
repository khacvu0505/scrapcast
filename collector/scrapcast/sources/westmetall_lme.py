"""LME official prices (cash settlement, 3-month, warehouse stock) via westmetall.com.

The page lists the current year; older years via `&year=YYYY` (checked 14/12/2026: 2025 has 253 days, same columns).
The daily run reads the current year and stores it, so history is kept even if old years disappear.
Signals should use the 3-month price: cash has short squeeze spikes (±8% in a day).
"""
from __future__ import annotations

import html
import re
from datetime import datetime

from scrapcast import http_client
from scrapcast.models import Observation

URL = "https://www.westmetall.com/en/markdaten.php?action=table&field={field}"

# metal code -> westmetall field name
METALS = {"CU": "LME_Cu_cash", "AL": "LME_Al_cash", "PB": "LME_Pb_cash"}

_ROW_RE = re.compile(r"<tr[^>]*>(.*?)</tr>", re.S)
_CELL_RE = re.compile(r"<td[^>]*>(.*?)</td>", re.S)
_HEAD_RE = re.compile(r"<th[^>]*>(.*?)</th>", re.S)
_TAG_RE = re.compile(r"<[^>]+>")
# Columns are read by position, so the header must say exactly this order.
EXPECTED_HEADER = ("date", "cash-settlement", "3-month", "stock")


def _cells(row_html: str, pattern: re.Pattern = _CELL_RE) -> list[str]:
    return [html.unescape(_TAG_RE.sub("", c)).strip() for c in pattern.findall(row_html)]


def _check_headers(raw_html: str) -> None:
    """Raise if any table header is missing or in another column order."""
    headers = [h for h in (_cells(r, _HEAD_RE) for r in _ROW_RE.findall(raw_html)) if h]
    if not headers:
        raise ValueError("westmetall: no table header found (layout change?)")
    for head in headers:
        if len(head) < 4 or not all(exp in got.lower() for exp, got in zip(EXPECTED_HEADER, head)):
            raise ValueError(f"westmetall: unexpected columns {head}")


def _number(text: str) -> float | None:
    cleaned = text.replace(",", "").strip()
    try:
        return float(cleaned)
    except ValueError:
        return None  # "-" or empty: no value that day


def parse(raw_html: str, metal: str, url: str = "") -> list[Observation]:
    """Return cash, 3-month and stock observations for every dated row in the table."""
    _check_headers(raw_html)
    out: list[Observation] = []
    for row in _ROW_RE.findall(raw_html):
        cells = _cells(row)
        if len(cells) < 4:
            continue
        try:
            day = datetime.strptime(cells[0], "%d. %B %Y").date().isoformat()
        except ValueError:
            continue  # header or non-data row
        for suffix, text, unit in (("CASH", cells[1], "USD/t"), ("3M", cells[2], "USD/t"), ("STOCK", cells[3], "t")):
            value = _number(text)
            if value is not None:
                out.append(Observation(f"LME_{metal}_{suffix}", day, value, unit, "westmetall", url))
    return out


def url_for(metal: str, year: int | None = None) -> str:
    """Current-year table, or a past year's table (backfill)."""
    url = URL.format(field=METALS[metal])
    return url if year is None else f"{url}&year={year}"


def fetch(metal: str, year: int | None = None) -> list[Observation]:
    url = url_for(metal, year)
    return parse(http_client.get(url).text, metal, url)
