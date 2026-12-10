"""Daily collection: run every source independently, store prices, log the outcome.

Statuses: OK, PARTIAL (some expected series missing), FAILED, NO_TRADING (SHFE 404 only),
SKIPPED (rate limit). A failing source never blocks the others, nothing is invented, and
the log is written even if something unexpected breaks.
"""
from __future__ import annotations

import csv
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Callable
from zoneinfo import ZoneInfo

from scrapcast import http_client
from scrapcast import world_price_store as store
from scrapcast.models import FetchLogEntry, Observation
from scrapcast.sources import fred_brent, shfe_daily, vietcombank_fx, westmetall_lme, yahoo_comex

SHFE_LOOKBACK_DAYS = 5          # weekdays in this window are retried until stored
SHFE_PAUSE_SECONDS = 1.0
SHFE_SERIES = set(shfe_daily.PRODUCTS.values())
FRED_SINCE = "2026-01-01"       # keep the CSV small; backfill can go further
VCB_MIN_GAP_SECONDS = 300       # Vietcombank: max one request per 5 minutes
PROTECT_DAYS = 7                # rows older than this must not be mass-rewritten


def shanghai_today(now: datetime | None = None) -> date:
    """SHFE trading date. On a UTC runner at 23:30 this is already the next day."""
    return (now or datetime.now(timezone.utc)).astimezone(ZoneInfo("Asia/Shanghai")).date()


def _run(name: str, fetch: Callable[[], list[Observation]], prices: Path, *,
         protect_before: str | None, not_found: str = "FAILED",
         expected: set[str] | None = None) -> FetchLogEntry:
    try:
        rows = fetch()
        if not rows:
            return FetchLogEntry(name, "FAILED", detail="parsed 0 rows (layout change?)")
        added, changed = store.upsert(rows, prices, protect_before)
    except http_client.NotFound:
        return FetchLogEntry(name, not_found, detail="HTTP 404")
    except Exception as exc:  # noqa: BLE001 — every source error is logged, never raised
        return FetchLogEntry(name, "FAILED", detail=f"{type(exc).__name__}: {exc}"[:300])
    missing = sorted((expected or set()) - {r.series_key for r in rows})
    status = "PARTIAL" if missing else "OK"
    detail = f"added={added} changed={changed}" + (f" missing={','.join(missing)}" if missing else "")
    return FetchLogEntry(name, status, rows=len(rows), detail=detail)


def _shfe_days_to_fetch(today: date, prices: Path) -> list[date]:
    """Weekdays in the lookback window that do not yet have all SHFE series."""
    stored: dict[str, set[str]] = {}
    for key, day in store.load_rows(prices):
        if key in SHFE_SERIES:
            stored.setdefault(day, set()).add(key)
    days = []
    for back in range(SHFE_LOOKBACK_DAYS, 0, -1):   # today's session is not closed at 06:30
        day = today - timedelta(days=back)
        if day.weekday() < 5 and stored.get(day.isoformat(), set()) != SHFE_SERIES:
            days.append(day)
    return days


def _vcb_called_recently(log: Path, now: datetime) -> bool:
    if not log.exists():
        return False
    with log.open(encoding="utf-8", newline="") as fh:
        times = [r["run_at"] for r in csv.DictReader(fh)
                 if r["source"] == "vietcombank" and r["status"] != "SKIPPED"]
    return bool(times) and (now - datetime.fromisoformat(times[-1])).total_seconds() < VCB_MIN_GAP_SECONDS


def _collect_shfe(today: date, prices: Path, protect: str) -> list[FetchLogEntry]:
    days = _shfe_days_to_fetch(today, prices)
    results = []
    for i, day in enumerate(days):
        if i:
            time.sleep(SHFE_PAUSE_SECONDS)
        results.append(_run(f"shfe:{day.isoformat()}", lambda d=day: shfe_daily.fetch(d), prices,
                            protect_before=protect, not_found="NO_TRADING", expected=SHFE_SERIES))
    window = {(today - timedelta(days=b)).isoformat() for b in range(1, SHFE_LOOKBACK_DAYS + 1)}
    have_any = any(k in SHFE_SERIES and d in window for k, d in store.load_rows(prices))
    if days and not have_any and all(r.status == "NO_TRADING" for r in results):
        results.append(FetchLogEntry("shfe", "FAILED",
                                     detail="no SHFE file for any weekday in 5 days (URL change or long holiday?)"))
    return results


def collect(today: date | None = None, prices: Path = store.PRICES_FILE,
            log: Path = store.FETCH_LOG_FILE) -> list[FetchLogEntry]:
    """today: SHFE trading date to plan from (default: now in Asia/Shanghai)."""
    now = datetime.now(timezone.utc)
    today = today or shanghai_today(now)
    protect = (today - timedelta(days=PROTECT_DAYS)).isoformat()
    results: list[FetchLogEntry] = []
    try:
        for metal in westmetall_lme.METALS:
            results.append(_run(f"westmetall:{metal}", lambda m=metal: westmetall_lme.fetch(m), prices,
                                protect_before=protect))
        if _vcb_called_recently(log, now):
            results.append(FetchLogEntry("vietcombank", "SKIPPED", detail="called < 5 min ago"))
        else:
            results.append(_run("vietcombank", vietcombank_fx.fetch, prices, protect_before=protect))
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
