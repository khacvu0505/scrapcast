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


def patch_sources(monkeypatch, *, shfe=None, calls=None):
    monkeypatch.setattr(collector.westmetall_lme, "fetch", lambda m: [fake_obs(f"LME_{m}_3M")])
    monkeypatch.setattr(collector.vietcombank_fx, "fetch", lambda: [fake_obs("USDVND_VCB_SELL")])
    monkeypatch.setattr(collector.fred_brent, "fetch", lambda since=None: [fake_obs("BRENT_FRED")])
    monkeypatch.setattr(collector.yahoo_comex, "fetch", lambda s: [fake_obs(f"Y_{s}")])

    def default_shfe(day):
        return [fake_obs(k, day.isoformat()) for k in SHFE_KEYS]

    def shfe_wrapper(day):
        if calls is not None:
            calls.append(day)
        return (shfe or default_shfe)(day)
    monkeypatch.setattr(collector.shfe_daily, "fetch", shfe_wrapper)
    monkeypatch.setattr(collector, "SHFE_PAUSE_SECONDS", 0)
    monkeypatch.setattr(collector, "VCB_MIN_GAP_SECONDS", 0)   # most tests run collect twice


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


def test_zero_rows_counts_as_failure(paths, monkeypatch):
    patch_sources(monkeypatch)
    monkeypatch.setattr(collector.vietcombank_fx, "fetch", lambda: [])
    vcb = next(r for r in collector.collect(date(2026, 12, 10), *paths) if r.source == "vietcombank")
    assert vcb.status == "FAILED" and "0 rows" in vcb.detail


def test_vietcombank_skipped_when_called_less_than_5_minutes_ago(paths, monkeypatch):
    patch_sources(monkeypatch)
    monkeypatch.setattr(collector, "VCB_MIN_GAP_SECONDS", 300)
    collector.collect(date(2026, 12, 10), *paths)
    second = collector.collect(date(2026, 12, 10), *paths)
    assert status_of(second)["vietcombank"] == "SKIPPED"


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
