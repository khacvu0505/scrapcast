"""Daily collection: run every source independently, store prices, log the outcome.

Statuses: OK, PARTIAL (some expected series missing), FAILED, NO_TRADING (SHFE 404 only).
A failing source never blocks the others, nothing is invented, and the log is written
even if something unexpected breaks.
"""
from __future__ import annotations

import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Callable
from zoneinfo import ZoneInfo

from scrapcast import http_client
from scrapcast import world_price_store as store
from scrapcast.models import FetchLogEntry, Observation
from scrapcast.sources import fred_brent, shfe_daily, vietcombank_history, westmetall_lme, yahoo_comex

SHFE_LOOKBACK_DAYS = 5          # weekdays in this window are retried until stored
SHFE_PAUSE_SECONDS = 1.0
SHFE_SERIES = set(shfe_daily.PRODUCTS.values()) - shfe_daily.TEST_ONLY   # required: what the page uses
FRED_SINCE = "2026-01-01"       # keep the CSV small; backfill can go further
FX_LOOKBACK_DAYS = 5            # closed days in this window are fetched until stored
FX_PAUSE_SECONDS = 5.0          # Vietcombank API limit unknown: stay slow
FX_SERIES = set(vietcombank_history.CURRENCIES.values())
FX_FINAL_URL = vietcombank_history.URL.split("?")[0]   # rows from this API hold the day's final rate
PROTECT_DAYS = 7                # rows older than this must not be mass-rewritten
BRENT_YAHOO_SYMBOL = "BZ=F"     # data only (phase 10, O8): not a driver or cross-check yet
BRENT_YAHOO_HISTORY = "1y"      # backfill range; Yahoo serves about a year of daily bars


def shanghai_today(now: datetime | None = None) -> date:
    """SHFE trading date. On a UTC runner at 23:30 this is already the next day."""
    return (now or datetime.now(timezone.utc)).astimezone(ZoneInfo("Asia/Shanghai")).date()


def vietnam_today(now: datetime | None = None) -> date:
    """Vietcombank's day: only days BEFORE this one are over (final rate known)."""
    return (now or datetime.now(timezone.utc)).astimezone(ZoneInfo("Asia/Ho_Chi_Minh")).date()


def _run(name: str, fetch: Callable[[], list[Observation]], prices: Path, *,
         protect_before: str | None, not_found: str = "FAILED",
         expected: set[str] | None = None, optional: frozenset[str] = frozenset()) -> FetchLogEntry:
    try:
        rows = fetch()
        if not rows:
            return FetchLogEntry(name, "FAILED", detail="parsed 0 rows (layout change?)")
        added, changed = store.upsert(rows, prices, protect_before)
    except http_client.NotFound:
        return FetchLogEntry(name, not_found, detail="HTTP 404")
    except Exception as exc:  # noqa: BLE001 — every source error is logged, never raised
        return FetchLogEntry(name, "FAILED", detail=f"{type(exc).__name__}: {exc}"[:300])
    got = {r.series_key for r in rows}
    missing, missing_optional = sorted((expected or set()) - got), sorted(optional - got)
    status = "PARTIAL" if missing else "OK"
    detail = f"added={added} changed={changed}" + (f" missing={','.join(missing)}" if missing else "")
    detail += f" missing_test_only={','.join(missing_optional)}" if missing_optional else ""   # logged, never a failure
    return FetchLogEntry(name, status, rows=len(rows), detail=detail)


def shfe_days_to_fetch(first: date, end: date, prices: Path) -> list[date]:
    """Weekdays first..end-1 that do not yet have all SHFE series."""
    stored: dict[str, set[str]] = {}
    for key, day in store.load_rows(prices):
        if key in SHFE_SERIES:
            stored.setdefault(day, set()).add(key)
    days, day = [], first
    while day < end:
        if day.weekday() < 5 and stored.get(day.isoformat(), set()) != SHFE_SERIES:
            days.append(day)
        day += timedelta(days=1)
    return days


def fx_days_to_fetch(first: date, end: date, prices: Path) -> list[date]:
    """Days first..end-1 (every calendar day) without both final VCB rates.
    A row from the old intraday XML source counts as missing, so it is replaced by the final rate."""
    final: dict[str, set[str]] = {}
    for (key, day), row in store.load_rows(prices).items():
        if key in FX_SERIES and row.get("source_url", "").startswith(FX_FINAL_URL):
            final.setdefault(day, set()).add(key)
    days, day = [], first
    while day < end:
        if final.get(day.isoformat(), set()) != FX_SERIES:
            days.append(day)
        day += timedelta(days=1)
    return days


def _fetch_days(name: str, fetch: Callable[[date], list[Observation]], days: list[date], pause: float,
                prices: Path, protect: str | None, expected: set[str], not_found: str = "FAILED",
                optional: frozenset[str] = frozenset(),
                on_result: Callable[[FetchLogEntry], None] | None = None) -> list[FetchLogEntry]:
    """One request per day, with a pause between requests. Stops at the first 4xx refusal."""
    results = []
    for i, day in enumerate(days):
        if i:
            time.sleep(pause)
        entry = _run(f"{name}:{day.isoformat()}", lambda d=day: fetch(d), prices,
                     protect_before=protect, not_found=not_found, expected=expected,
                     optional=optional)
        results.append(entry)
        if on_result:
            on_result(entry)
        if entry.detail.startswith("ClientError"):
            break                       # the site refused us: stop instead of hammering it
    return results


def fetch_fx_days(days: list[date], prices: Path, protect: str | None,
                  on_result: Callable[[FetchLogEntry], None] | None = None) -> list[FetchLogEntry]:
    return _fetch_days("vietcombank", vietcombank_history.fetch, days, FX_PAUSE_SECONDS, prices, protect,
                       FX_SERIES, on_result=on_result)


def fetch_shfe_days(days: list[date], prices: Path, protect: str | None,
                    on_result: Callable[[FetchLogEntry], None] | None = None) -> list[FetchLogEntry]:
    return _fetch_days("shfe", shfe_daily.fetch, days, SHFE_PAUSE_SECONDS, prices, protect, SHFE_SERIES,
                       not_found="NO_TRADING", optional=shfe_daily.TEST_ONLY, on_result=on_result)


def _collect_shfe(today: date, prices: Path, protect: str) -> list[FetchLogEntry]:
    # today's session is not closed at 06:30 -> only earlier weekdays
    days = shfe_days_to_fetch(today - timedelta(days=SHFE_LOOKBACK_DAYS), today, prices)
    results = fetch_shfe_days(days, prices, protect)
    window = {(today - timedelta(days=b)).isoformat() for b in range(1, SHFE_LOOKBACK_DAYS + 1)}
    have_any = any(k in SHFE_SERIES and d in window for k, d in store.load_rows(prices))
    if days and not have_any and all(r.status == "NO_TRADING" for r in results):
        results.append(FetchLogEntry("shfe", "FAILED",
                                     detail="no SHFE file for any weekday in 5 days (URL change or long holiday?)"))
    return results


def collect(today: date | None = None, prices: Path = store.PRICES_FILE,
            log: Path = store.FETCH_LOG_FILE) -> list[FetchLogEntry]:
    """today: SHFE trading date to plan from (default: now in Asia/Shanghai); when given,
    it is also the Vietnam day whose earlier days get their final exchange rate."""
    now = datetime.now(timezone.utc)
    fx_today = today
    today = today or shanghai_today(now)
    protect = (today - timedelta(days=PROTECT_DAYS)).isoformat()
    results: list[FetchLogEntry] = []
    try:
        for metal in westmetall_lme.METALS:
            results.append(_run(f"westmetall:{metal}", lambda m=metal: westmetall_lme.fetch(m), prices,
                                protect_before=protect))
        fx_end = fx_today or vietnam_today(now)
        results.extend(fetch_fx_days(fx_days_to_fetch(fx_end - timedelta(days=FX_LOOKBACK_DAYS), fx_end, prices),
                                     prices, protect))
        results.append(_run("fred:brent", lambda: fred_brent.fetch(since=FRED_SINCE), prices,
                            protect_before=protect))
        for symbol in yahoo_comex.SYMBOLS:
            results.append(_run(f"yahoo:{symbol}", lambda s=symbol: yahoo_comex.fetch(s), prices,
                                protect_before=protect))
        results.extend(_collect_shfe(today, prices, protect))
    except Exception as exc:  # noqa: BLE001 — unexpected bug: still leave a trace in the log
        results.append(FetchLogEntry("collector", "FAILED", detail=f"{type(exc).__name__}: {exc}"[:300]))
    finally:
        store.append_log(results, log)
    return results


def backfill(first: date, prices: Path = store.PRICES_FILE, log: Path = store.FETCH_LOG_FILE,
             now: datetime | None = None,
             on_result: Callable[[FetchLogEntry], None] | None = None) -> list[FetchLogEntry]:
    """One-off: fill LME (one Westmetall page per past year), FRED Brent, SHFE (weekdays), final VCB rates (every day)
    and Yahoo Brent BZ=F (one request)
    from `first` up to the last closed day. Already-stored days are skipped, so it can be stopped and run again.
    Only ADDS rows; changing more than a few old rows still aborts (store protection)."""
    now = now or datetime.now(timezone.utc)
    shfe_end, fx_end = shanghai_today(now), vietnam_today(now)
    protect = (fx_end - timedelta(days=PROTECT_DAYS)).isoformat()
    results: list[FetchLogEntry] = []

    def keep(entry: FetchLogEntry) -> None:   # collect as we go, so Ctrl+C loses nothing
        results.append(entry)
        if on_result:
            on_result(entry)
    try:
        # LME (phase 20): one page per PAST year (the current year comes with the daily run); keep days >= first
        for year in range(first.year, fx_end.year):
            for metal in westmetall_lme.METALS:
                keep(_run(f"westmetall:{metal}:{year}",
                          lambda m=metal, y=year: [o for o in westmetall_lme.fetch(m, y)
                                                   if o.as_of_date >= first.isoformat()],
                          prices, protect_before=protect))
        if first.isoformat() < FRED_SINCE:   # the daily run already covers FRED_SINCE onwards
            keep(_run("fred:brent", lambda: fred_brent.fetch(since=first.isoformat()), prices, protect_before=protect))
        fetch_shfe_days(shfe_days_to_fetch(first, shfe_end, prices), prices, protect, keep)
        fetch_fx_days(fx_days_to_fetch(first, fx_end, prices), prices, protect, keep)
        # Yahoo Brent (data only, phase 10): one request for ~1 year; days already stored are unchanged
        keep(_run(f"yahoo:{BRENT_YAHOO_SYMBOL}",
                  lambda: [o for o in yahoo_comex.fetch(BRENT_YAHOO_SYMBOL, BRENT_YAHOO_HISTORY)
                           if o.as_of_date >= first.isoformat()],
                  prices, protect_before=protect))
    except Exception as exc:  # noqa: BLE001 — still leave a trace in the log
        results.append(FetchLogEntry("backfill", "FAILED", detail=f"{type(exc).__name__}: {exc}"[:300]))
    finally:
        store.append_log(results, log)   # also on Ctrl+C: what was stored is logged
    return results
