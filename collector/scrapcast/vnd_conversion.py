"""Convert world prices to VND per kg (metals) or VND per litre (oil).

FX comes from the same day, or the latest earlier day (forward-fill over bank
holidays). If no FX exists on or before the day, the result is None — never a guess.
"""
from __future__ import annotations

from bisect import bisect_right
from datetime import date

KG_PER_TONNE = 1000.0
POUNDS_PER_TONNE = 2204.62262
LITRES_PER_BARREL = 158.987
MAX_FX_AGE_DAYS = 7   # long enough for Tết; older FX is treated as missing


def value_on_or_before(points: list[tuple[str, float]], day: str,
                       max_age_days: int | None = MAX_FX_AGE_DAYS) -> float | None:
    """points: sorted (YYYY-MM-DD, value). Latest value with date <= day, at most
    max_age_days old (None = no age limit)."""
    dates = [d for d, _ in points]
    i = bisect_right(dates, day)
    if not i:
        return None
    found_day, value = points[i - 1]
    if max_age_days is not None and (date.fromisoformat(day) - date.fromisoformat(found_day)).days > max_age_days:
        return None
    return value


def to_vnd(value: float, unit: str, usd_vnd: float | None, cny_vnd: float | None) -> tuple[float | None, str]:
    """Return (converted value, unit). None when the needed FX rate is missing."""
    if unit == "USD/t":
        return (None if usd_vnd is None else value * usd_vnd / KG_PER_TONNE), "VND/kg"
    if unit == "CNY/t":
        return (None if cny_vnd is None else value * cny_vnd / KG_PER_TONNE), "VND/kg"
    if unit == "USD/lb":
        return (None if usd_vnd is None else value * POUNDS_PER_TONNE * usd_vnd / KG_PER_TONNE), "VND/kg"
    if unit == "USD/bbl":
        return (None if usd_vnd is None else value * usd_vnd / LITRES_PER_BARREL), "VND/litre"
    raise ValueError(f"no VND conversion for unit {unit!r}")
