"""Collector behaviour with the network mocked out (no real HTTP in tests)."""
from datetime import date, datetime, timezone

import pytest

from scrapcast import collector, http_client
from scrapcast.models import Observation

SHFE_KEYS = sorted(collector.SHFE_SERIES)


def fake_obs(key, day="2026-12-09", value=1.0):
    return Observation(key, day, value, "USD/t", "test", "")


@pytest.fixture
def paths(tmp_path):
    return tmp_path / "p.csv", tmp_path / "l.csv"


def final_fx(day):
    url = collector.vietcombank_history.URL.format(day=day.isoformat())
    return [Observation(k, day.isoformat(), 1.0, "VND/X", "vietcombank", url) for k in sorted(collector.FX_SERIES)]


def patch_sources(monkeypatch, *, shfe=None, calls=None, fx=None, fx_calls=None):
    monkeypatch.setattr(collector.westmetall_lme, "fetch", lambda m: [fake_obs(f"LME_{m}_3M")])

    def fx_wrapper(day):
        if fx_calls is not None:
            fx_calls.append(day)
        return (fx or final_fx)(day)
    monkeypatch.setattr(collector.vietcombank_history, "fetch", fx_wrapper)
    monkeypatch.setattr(collector, "FX_PAUSE_SECONDS", 0)
    monkeypatch.setattr(collector.fred_brent, "fetch", lambda since=None: [fake_obs("BRENT_FRED")])
    monkeypatch.setattr(collector.yahoo_comex, "fetch", lambda s, range_="5d": [fake_obs(f"Y_{s}")])

    def default_shfe(day):
        return [fake_obs(k, day.isoformat()) for k in SHFE_KEYS]

    def shfe_wrapper(day):
        if calls is not None:
            calls.append(day)
        return (shfe or default_shfe)(day)
    monkeypatch.setattr(collector.shfe_daily, "fetch", shfe_wrapper)
    monkeypatch.setattr(collector, "SHFE_PAUSE_SECONDS", 0)


def status_of(results):
    return {r.source: r.status for r in results}


def test_failed_source_is_logged_and_others_still_stored(paths, monkeypatch):
    patch_sources(monkeypatch)
    monkeypatch.setattr(collector.fred_brent, "fetch", lambda since=None: (_ for _ in ()).throw(RuntimeError("x")))
    results = collector.collect(date(2026, 12, 10), *paths)
    assert status_of(results)["fred:brent"] == "FAILED"
    assert status_of(results)["westmetall:AL"] == "OK"
    assert "BRENT_FRED" not in paths[0].read_text()        # nothing invented for the failed source


def test_404_outside_shfe_is_a_failure_not_a_holiday(paths, monkeypatch):
    patch_sources(monkeypatch)
    def gone(m):
        raise http_client.NotFound("moved")
    monkeypatch.setattr(collector.westmetall_lme, "fetch", gone)
    assert status_of(collector.collect(date(2026, 12, 10), *paths))["westmetall:CU"] == "FAILED"


def test_shfe_404_day_is_retried_next_run(paths, monkeypatch):
    calls, flaky = [], {"down": True}
    def shfe(day):
        if day == date(2026, 12, 8) and flaky["down"]:
            raise http_client.NotFound("late file")
        return [fake_obs(k, day.isoformat()) for k in SHFE_KEYS]
    patch_sources(monkeypatch, shfe=shfe, calls=calls)
    first = collector.collect(date(2026, 12, 10), *paths)   # Thu: weekdays Mon 7, Tue 8, Wed 9
    assert calls == [date(2026, 12, 7), date(2026, 12, 8), date(2026, 12, 9)]
    assert status_of(first)["shfe:2026-12-08"] == "NO_TRADING"
    calls.clear(); flaky["down"] = False
    second = collector.collect(date(2026, 12, 10), *paths)
    assert calls == [date(2026, 12, 8)]                      # only the missing day, now stored
    assert status_of(second)["shfe:2026-12-08"] == "OK"


def test_all_shfe_days_404_raises_a_failed_entry(paths, monkeypatch):
    def gone(day):
        raise http_client.NotFound("url changed")
    patch_sources(monkeypatch, shfe=gone)
    results = collector.collect(date(2026, 12, 10), *paths)
    assert status_of(results)["shfe"] == "FAILED"


def test_partial_shfe_file_is_flagged_and_refetched(paths, monkeypatch):
    calls = []
    patch_sources(monkeypatch, shfe=lambda d: [fake_obs(k, d.isoformat()) for k in SHFE_KEYS if k != "SHFE_HC"],
                  calls=calls)
    first = collector.collect(date(2026, 12, 10), *paths)
    entry = next(r for r in first if r.source == "shfe:2026-12-09")
    assert entry.status == "PARTIAL" and "SHFE_HC" in entry.detail
    calls.clear()
    collector.collect(date(2026, 12, 10), *paths)
    assert date(2026, 12, 9) in calls                       # incomplete day asked again


def test_shfe_file_without_test_only_series_is_still_complete(paths, monkeypatch):
    # phase 23: lead and cast alloy are a background test; the page must not show SHFE as failed without them
    calls = []
    patch_sources(monkeypatch, calls=calls)                 # SHFE_KEYS = the series the page uses
    entry = next(r for r in collector.collect(date(2026, 12, 10), *paths) if r.source == "shfe:2026-12-09")
    assert entry.status == "OK" and "missing_test_only=SHFE_AD,SHFE_PB" in entry.detail
    calls.clear()
    collector.collect(date(2026, 12, 10), *paths)
    assert calls == []                                      # and the day is not asked again


def test_zero_rows_counts_as_failure(paths, monkeypatch):
    patch_sources(monkeypatch, fx=lambda day: [])
    vcb = next(r for r in collector.collect(date(2026, 12, 10), *paths) if r.source == "vietcombank:2026-12-09")
    assert vcb.status == "FAILED" and "0 rows" in vcb.detail


def test_fx_only_closed_days_and_only_missing_ones(paths, monkeypatch):
    fx_calls = []
    patch_sources(monkeypatch, fx_calls=fx_calls)
    collector.collect(date(2026, 12, 10), *paths)
    # every calendar day (weekends too) of the 5 days BEFORE today; today's rate is not final yet
    assert fx_calls == [date(2026, 12, d) for d in (5, 6, 7, 8, 9)]
    fx_calls.clear()
    collector.collect(date(2026, 12, 10), *paths)
    assert fx_calls == []                                      # stored days are never asked again


def test_intraday_xml_rate_is_replaced_by_final_rate(paths, monkeypatch):
    from scrapcast import world_price_store as store
    store.upsert([Observation("USDVND_VCB_SELL", "2026-12-10", 26160.0, "VND/USD", "vietcombank",
                              "https://portal.vietcombank.com.vn/Usercontrols/TVPortal.TyGia/pXML.aspx")], paths[0])
    fx_calls = []
    patch_sources(monkeypatch, fx_calls=fx_calls)
    collector.collect(date(2026, 12, 11), *paths)
    assert date(2026, 12, 10) in fx_calls
    row = store.load_rows(paths[0])[("USDVND_VCB_SELL", "2026-12-10")]
    assert row["source_url"].startswith(collector.FX_FINAL_URL) and float(row["value"]) == 1.0


def test_fx_partial_day_is_flagged_and_refetched(paths, monkeypatch):
    fx_calls = []
    patch_sources(monkeypatch, fx=lambda day: final_fx(day)[:1], fx_calls=fx_calls)
    first = collector.collect(date(2026, 12, 10), *paths)
    assert status_of(first)["vietcombank:2026-12-09"] == "PARTIAL"
    fx_calls.clear()
    collector.collect(date(2026, 12, 10), *paths)
    assert date(2026, 12, 9) in fx_calls


def test_fx_stops_at_first_refusal(paths, monkeypatch):
    fx_calls = []
    def refused(day):
        raise http_client.ClientError("HTTP 429")
    patch_sources(monkeypatch, fx=refused, fx_calls=fx_calls)
    results = collector.collect(date(2026, 12, 10), *paths)
    assert len(fx_calls) == 1                                  # no hammering after a 4xx
    assert status_of(results)["vietcombank:2026-12-05"] == "FAILED"


def test_vietnam_today_on_utc_runner():
    # 23:30 UTC on 12-09 = 06:30 on 12-10 in Vietnam -> 12-09 is the last closed day
    assert collector.vietnam_today(datetime(2026, 12, 9, 23, 30, tzinfo=timezone.utc)) == date(2026, 12, 10)


def test_unexpected_error_still_writes_log(paths, monkeypatch):
    patch_sources(monkeypatch)
    monkeypatch.setattr(collector, "_collect_shfe", lambda *a: 1 / 0)
    results = collector.collect(date(2026, 12, 10), *paths)
    assert status_of(results)["collector"] == "FAILED"
    assert "ZeroDivisionError" in paths[1].read_text() and "westmetall:CU" in paths[1].read_text()


def test_shanghai_today_on_utc_runner():
    # GitHub cron 23:30 UTC on 12-09 = 07:30 on 12-10 in Shanghai -> yesterday's (12-09) session is due
    assert collector.shanghai_today(datetime(2026, 12, 9, 23, 30, tzinfo=timezone.utc)) == date(2026, 12, 10)
    assert collector.shanghai_today(datetime(2026, 12, 9, 10, 0, tzinfo=timezone.utc)) == date(2026, 12, 9)


def test_backfill_fills_shfe_weekdays_and_every_fx_day_up_to_yesterday(paths, monkeypatch):
    calls, fx_calls = [], []
    patch_sources(monkeypatch, calls=calls, fx_calls=fx_calls)
    now = datetime(2026, 12, 9, 23, 30, tzinfo=timezone.utc)          # 06:30 on 12-10 in Vietnam
    shown = []
    collector.backfill(date(2026, 12, 3), *paths, now=now, on_result=shown.append)
    assert calls == [date(2026, 12, d) for d in (3, 4, 7, 8, 9)]       # weekdays only, before today
    assert fx_calls == [date(2026, 12, d) for d in range(3, 10)]       # every day, before today
    assert len(shown) == 13 and "shfe:2026-12-03" in paths[1].read_text()   # 5 SHFE + 7 FX + 1 Yahoo Brent
    calls.clear(); fx_calls.clear()
    collector.backfill(date(2026, 12, 3), *paths, now=now)
    assert calls == [] and fx_calls == []                               # run again: nothing left to ask


def test_backfill_keeps_shfe_holidays_as_no_trading_and_logs_on_interrupt(paths, monkeypatch):
    def shfe(day):
        if day == date(2026, 12, 4):
            raise http_client.NotFound("holiday")
        return [fake_obs(k, day.isoformat()) for k in SHFE_KEYS]
    def stop(day):
        raise KeyboardInterrupt
    patch_sources(monkeypatch, shfe=shfe, fx=stop)
    now = datetime(2026, 12, 9, 23, 30, tzinfo=timezone.utc)
    with pytest.raises(KeyboardInterrupt):
        collector.backfill(date(2026, 12, 3), *paths, now=now)
    log = paths[1].read_text()
    assert "shfe:2026-12-04,NO_TRADING" in log and "shfe:2026-12-09,OK" in log   # Ctrl+C still writes the log


def test_daily_collect_stores_yahoo_brent_as_its_own_source(paths, monkeypatch):
    patch_sources(monkeypatch)
    results = collector.collect(date(2026, 12, 10), *paths)
    assert status_of(results)["yahoo:BZ=F"] == "OK"
    assert "Y_BZ=F" in paths[0].read_text()


def test_backfill_takes_yahoo_brent_history_from_first_day_only_and_once(paths, monkeypatch):
    patch_sources(monkeypatch)
    asked = []

    def bz(symbol, range_="5d"):
        asked.append((symbol, range_))
        return [Observation("BRENT_YAHOO", d, 90.0, "USD/bbl", "yahoo", "") for d in ("2026-12-02", "2026-12-04")]
    monkeypatch.setattr(collector.yahoo_comex, "fetch", bz)
    now = datetime(2026, 12, 9, 23, 30, tzinfo=timezone.utc)
    collector.backfill(date(2026, 12, 3), *paths, now=now)
    assert asked == [("BZ=F", "1y")]                                   # one request, not one per day
    stored = paths[0].read_text()
    assert "BRENT_YAHOO,2026-12-04" in stored and "BRENT_YAHOO,2026-12-02" not in stored   # nothing before --from


def test_backfill_reads_lme_per_past_year_and_fred_from_first_day(paths, monkeypatch):
    patch_sources(monkeypatch)
    lme_asked, fred_asked = [], []

    def lme(metal, year=None):
        lme_asked.append((metal, year))
        return [fake_obs(f"LME_{metal}_3M", d) for d in ("2024-12-31", "2025-01-02")]
    monkeypatch.setattr(collector.westmetall_lme, "fetch", lme)
    monkeypatch.setattr(collector.fred_brent, "fetch", lambda since=None: fred_asked.append(since) or [])
    monkeypatch.setattr(collector, "SHFE_PAUSE_SECONDS", 0)
    now = datetime(2026, 1, 1, 23, 30, tzinfo=timezone.utc)            # Vietnam 02/01/2026: 2025 is a past year
    collector.backfill(date(2025, 1, 1), *paths, now=now)
    assert lme_asked == [(m, 2025) for m in collector.westmetall_lme.METALS]   # past years only, never the current one
    assert fred_asked == ["2025-01-01"]
    stored = paths[0].read_text()
    assert "LME_AL_3M,2025-01-02" in stored and "2024-12-31" not in stored   # nothing before --from


def test_backfill_inside_the_current_year_asks_no_old_lme_page_nor_fred(paths, monkeypatch):
    patch_sources(monkeypatch)
    asked = []
    monkeypatch.setattr(collector.westmetall_lme, "fetch", lambda m, year=None: asked.append(year) or [])
    monkeypatch.setattr(collector.fred_brent, "fetch", lambda since=None: asked.append(since) or [])
    collector.backfill(date(2026, 12, 3), *paths, now=datetime(2026, 12, 9, 23, 30, tzinfo=timezone.utc))
    assert asked == []
