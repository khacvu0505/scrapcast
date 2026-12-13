"""Read yard prices from the Google Sheet CSV export.

Only date, item and price matter (source is optional). Prices use Vietnamese comma
decimals ("10,5"). Several quotes for the same item on the same day (different yards)
are reduced to the daily median so one yard's level does not look like a price move.
Sources in config.SEPARATE_SOURCES (another yard's price list, phase 15) are kept OUT of the
main series and returned per source by other_series(), for comparison only.
"""
from __future__ import annotations

import csv
import io
import math
import re
import unicodedata
from dataclasses import dataclass
from datetime import date
from statistics import median

from scrapcast import config, http_client

_DMY = re.compile(r"^(\d{1,2})/(\d{1,2})/(\d{4})")      # Vietnamese locale: day first
_YMD = re.compile(r"^(\d{4})[-/](\d{1,2})[-/](\d{1,2})")


@dataclass(frozen=True)
class YardPrice:
    day: str        # YYYY-MM-DD (Ngày áp dụng, else date part of Ngày giờ tin)
    item: str       # canonical name (see config.ITEM_DRIVERS / ITEM_ALIASES)
    price: float    # thousand VND per kg (nhớt: per litre)
    source: str = ""  # "Nguồn" as typed (optional)


def _nfc(text: str) -> str:
    """Same Vietnamese letters can be typed as different byte sequences; unify them."""
    return unicodedata.normalize("NFC", text).replace("﻿", "")


def _canonical(name: str) -> str:
    clean = " ".join(_nfc(name).split())
    for known in config.ITEM_DRIVERS:
        if _nfc(known).lower() == clean.lower():
            return known
    return config.ITEM_ALIASES.get(clean.lower(), clean)


def separate_label(source: str) -> str | None:
    """Short label when the source is a yard kept apart (config.SEPARATE_SOURCES), else None."""
    key = " ".join(_nfc(source).split()).lower()
    return next((label for label, names in config.SEPARATE_SOURCES.items() if key in names), None)


def _day(text: str) -> str | None:
    """ISO (optionally with time), yyyy/mm/dd or dd/mm/yyyy -> YYYY-MM-DD; else None."""
    t = text.strip()
    for pattern, order in ((_YMD, (0, 1, 2)), (_DMY, (2, 1, 0))):
        m = pattern.match(t)
        if m:
            y, mo, d = (int(m.group(i + 1)) for i in order)
            try:
                return date(y, mo, d).isoformat()
            except ValueError:
                return None
    return None


def _price(text: str) -> float | None:
    cleaned = text.strip().replace(" ", "").replace(",", ".")
    try:
        value = float(cleaned)
    except ValueError:
        return None
    ok = math.isfinite(value) and config.YARD_PRICE_MIN <= value <= config.YARD_PRICE_MAX
    return value if ok else None     # e.g. "70000" (full VND instead of thousands) is rejected


def _column(header: list[str], prefix: str) -> str | None:
    return next((h for h in header if _nfc(h).strip().lower().startswith(prefix)), None)


def _today_vn() -> str:
    from datetime import datetime
    from zoneinfo import ZoneInfo
    return datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).date().isoformat()


def parse(raw_csv: str, today: str | None = None) -> tuple[list[YardPrice], list[str]]:
    """Return (prices, problems). Rows without a usable date/item/price, or dated in the
    future (a typo like 10/12/2027 would otherwise look like the latest price), go to problems."""
    today = today or _today_vn()
    reader = csv.DictReader(io.StringIO(raw_csv))
    header = reader.fieldnames or []
    col_day, col_time = _column(header, "ngày áp dụng"), _column(header, "ngày giờ")
    col_item, col_price = _column(header, "mặt hàng"), _column(header, "giá")
    col_source = _column(header, "nguồn")
    if not (col_item and col_price and (col_day or col_time)):
        raise ValueError(f"sheet: missing columns, got {header}")
    prices, problems = [], []
    for line_no, row in enumerate(reader, start=2):
        if not any((v or "").strip() for v in row.values()):
            continue                                       # fully blank row
        raw_day = (row.get(col_day) or "").strip() if col_day else ""
        day = _day(raw_day) if raw_day else _day((row.get(col_time) or "") if col_time else "")
        item = (row.get(col_item) or "").strip()
        price = _price(row.get(col_price) or "")
        if day is None or not item or price is None:
            problems.append(f"row {line_no}: skipped (day={day!r}, item={item!r}, price={row.get(col_price)!r})")
            continue
        if day > today:
            problems.append(f"row {line_no}: skipped, date {day} is in the future")
            continue
        source = (row.get(col_source) or "").strip() if col_source else ""
        prices.append(YardPrice(day, _canonical(item), price, source))
    return prices, problems


def _series(prices: list[YardPrice]) -> dict[str, list[tuple[str, float]]]:
    grouped: dict[str, dict[str, list[float]]] = {}
    for p in prices:
        grouped.setdefault(p.item, {}).setdefault(p.day, []).append(p.price)
    return {item: sorted((d, float(median(v))) for d, v in days.items()) for item, days in grouped.items()}


def daily_series(prices: list[YardPrice]) -> dict[str, list[tuple[str, float]]]:
    """item -> sorted [(day, median price of that day)] — our yard(s) only; separate sources are left out."""
    return _series([p for p in prices if separate_label(p.source) is None])


def other_series(prices: list[YardPrice]) -> dict[str, dict[str, list[tuple[str, float]]]]:
    """label -> item -> sorted [(day, price)] for each separate source (comparison only)."""
    out: dict[str, list[YardPrice]] = {}
    for p in prices:
        label = separate_label(p.source)
        if label:
            out.setdefault(label, []).append(p)
    return {label: _series(ps) for label, ps in sorted(out.items())}


def fetch() -> tuple[list[YardPrice], list[str]]:
    return parse(http_client.get(config.SHEET_CSV_URL).content.decode("utf-8-sig"))
