"""Parser tests on real responses saved on 2026-12-10 (tests/fixtures)."""
import json
from datetime import date
from pathlib import Path

import pytest

from scrapcast.sources import fred_brent, shfe_daily, vietcombank_history, westmetall_lme, yahoo_comex

FIX = Path(__file__).parent / "fixtures"


def read(name: str) -> str:
    return (FIX / name).read_text(encoding="utf-8")


def by_key(rows, key, day):
    return [r for r in rows if r.series_key == key and r.as_of_date == day]


def test_westmetall_parses_cash_3m_stock_for_whole_year():
    rows = westmetall_lme.parse(read("westmetall_lme_al.html"), "AL")
    keys = {r.series_key for r in rows}
    assert keys == {"LME_AL_CASH", "LME_AL_3M", "LME_AL_STOCK"}
    # values read by hand on 2026-12-10
    assert by_key(rows, "LME_AL_CASH", "2026-11-25")[0].value == 2849.0
    assert by_key(rows, "LME_AL_3M", "2026-11-25")[0].value == 2760.0
    assert by_key(rows, "LME_AL_STOCK", "2026-11-25")[0].value == 219200.0
    dates = sorted({r.as_of_date for r in rows})
    assert dates[0] == "2026-01-02" and dates[-1] == "2026-12-09"
    assert all(r.unit in ("USD/t", "t") for r in rows)


def test_westmetall_past_year_page_parses_the_same_way():
    # &year=2025 page saved 2026-12-14; values read by hand from the raw HTML
    rows = westmetall_lme.parse(read("westmetall_lme_al_2025.html"), "AL")
    assert by_key(rows, "LME_AL_3M", "2025-01-02")[0].value == 2561.0
    assert by_key(rows, "LME_AL_CASH", "2025-12-31")[0].value == 2968.0
    assert by_key(rows, "LME_AL_STOCK", "2025-12-31")[0].value == 511750.0
    dates = sorted({r.as_of_date for r in rows})
    assert dates[0] == "2025-01-02" and dates[-1] == "2025-12-31" and len(dates) == 253


def test_westmetall_url_adds_year_only_for_past_years():
    assert westmetall_lme.url_for("AL").endswith("field=LME_Al_cash")
    assert westmetall_lme.url_for("AL", 2025).endswith("field=LME_Al_cash&year=2025")


def test_shfe_picks_main_contract_and_keeps_prev_settlement():
    rows = shfe_daily.parse(read("shfe_kx20261209.json"), date(2026, 12, 9))
    got = {r.series_key: r for r in rows}
    assert set(got) == {"SHFE_CU", "SHFE_AL", "SHFE_RB", "SHFE_HC", "SHFE_PB", "SHFE_AD"}
    for r in rows:
        assert r.contract.isdigit() and len(r.contract) == 4
        assert r.prev_value is not None and r.value > 0
        assert r.unit == "CNY/t" and r.as_of_date == "2026-12-09"
    # aluminium main contract had rolled to 2702 by 2026-12-03
    assert got["SHFE_AL"].contract == "2702"


def test_vietcombank_history_usd_and_cny_sell():
    rows = vietcombank_history.parse(read("vietcombank_rates_20261209.json"), date(2026, 12, 9))
    got = {r.series_key: r for r in rows}
    assert set(got) == {"USDVND_VCB_SELL", "CNYVND_VCB_SELL"}
    # values read by hand on 2026-12-10 (final rates of 2026-12-09)
    assert got["USDVND_VCB_SELL"].value == 26140.0 and got["USDVND_VCB_SELL"].unit == "VND/USD"
    assert got["CNYVND_VCB_SELL"].value == 3949.53 and got["CNYVND_VCB_SELL"].unit == "VND/CNY"
    assert all(r.as_of_date == "2026-12-09" and r.source == "vietcombank" for r in rows)


def test_vietcombank_history_refuses_another_days_rates():
    with pytest.raises(ValueError, match="asked for 2026-12-08"):
        vietcombank_history.parse(read("vietcombank_rates_20261209.json"), date(2026, 12, 8))


def test_vietcombank_history_skips_missing_rates():
    data = json.loads(read("vietcombank_rates_20261209.json"))
    for row in data["Data"]:
        if row["currencyCode"] == "CNY":
            row["sell"] = "-"
    rows = vietcombank_history.parse(json.dumps(data), date(2026, 12, 9))
    assert [r.series_key for r in rows] == ["USDVND_VCB_SELL"]       # no CNY invented


def test_fred_skips_missing_and_respects_since():
    rows = fred_brent.parse(read("fred_brent.csv"))
    assert rows and all(r.series_key == "BRENT_FRED" and r.unit == "USD/bbl" for r in rows)
    assert rows[-1].as_of_date == "2026-12-08" and rows[-1].value == 101.36
    later = fred_brent.parse(read("fred_brent.csv"), since="2026-12-07")
    assert [r.as_of_date for r in later] == ["2026-12-07", "2026-12-08"]


def test_fred_ignores_dot_and_empty_values():
    raw = "observation_date,DCOILBRENTEU\n2026-12-01,.\n2026-12-02,\n2026-12-03,90.5\n"
    rows = fred_brent.parse(raw)
    assert [(r.as_of_date, r.value) for r in rows] == [("2026-12-03", 90.5)]


HG_SAVED_AT = 1796891700   # 2026-12-10 03:35 New York (just after the fixture's last trade)
BZ_SAVED_AT = 1796955600   # 2026-12-11 02:20 UTC (~09:20 VN)


def test_yahoo_copper_in_usd_per_pound_with_exchange_dates():
    rows = yahoo_comex.parse(read("yahoo_hg.json"), "HG=F", now=HG_SAVED_AT)
    assert rows and all(r.series_key == "COMEX_HG" and r.unit == "USD/lb" for r in rows)
    assert all(3 < r.value < 10 for r in rows)          # USD/lb range, not USD/t
    assert len({r.as_of_date for r in rows}) == len(rows)


def test_yahoo_brent_in_usd_per_barrel_drops_open_session():
    # fixture saved 2026-12-11 ~09:25 VN (12-10 session still open in New York)
    rows = yahoo_comex.parse(read("yahoo_bz.json"), "BZ=F", now=BZ_SAVED_AT)
    assert all(r.series_key == "BRENT_YAHOO" and r.unit == "USD/bbl" and r.source == "yahoo" for r in rows)
    assert [(r.as_of_date, r.value) for r in rows][-3:] == [("2026-12-07", 89.89), ("2026-12-08", 90.75), ("2026-12-09", 89.7)]


def test_yahoo_summer_bars_keep_their_own_date():
    # bars stamped at midnight New York time: 04:00 UTC in summer (EDT), 05:00 UTC in winter (EST)
    import json
    from datetime import datetime, timezone
    ts = [int(datetime(2026, 7, 15, 4, tzinfo=timezone.utc).timestamp()),    # Wed 15 Jul (EDT)
          int(datetime(2026, 12, 9, 5, tzinfo=timezone.utc).timestamp())]    # Wed 9 Dec (EST)
    raw = json.dumps({"chart": {"result": [{
        "meta": {"gmtoffset": -18000, "exchangeTimezoneName": "America/New_York"},
        "timestamp": ts, "indicators": {"quote": [{"close": [2600.0, 2887.0]}]}}]}})
    assert [r.as_of_date for r in yahoo_comex.parse(raw, "ALI=F")] == ["2026-07-15", "2026-12-09"]


def test_yahoo_drops_bar_of_session_still_open():
    # fixture saved 2026-12-10 03:33 New York time: the 12-10 session was still trading
    rows = yahoo_comex.parse(read("yahoo_hg.json"), "HG=F", now=HG_SAVED_AT)
    assert [r.as_of_date for r in rows] == ["2026-12-07", "2026-12-08", "2026-12-09"]


def test_yahoo_keeps_friday_bar_on_the_weekend():
    # real reply from Sun 2026-12-13 VN: Yahoo still lists Friday 12-11 as the current period
    # (ends Sat 04:59 UTC) and the last trade (Fri 21:59 UTC) is before that end. The period
    # is over at fetch time, so Friday's close is final and must be kept.
    from datetime import datetime, timezone
    run_at = datetime(2026, 12, 12, 23, 30, tzinfo=timezone.utc).timestamp()   # 06:30 VN on 13/12
    rows = yahoo_comex.parse(read("yahoo_hg_weekend.json"), "HG=F", now=run_at)
    assert [(r.as_of_date, r.value) for r in rows][-1] == ("2026-12-11", 5.389)


def test_yahoo_weekend_reply_still_drops_friday_while_friday_is_open():
    # same reply, read during Friday's period (before its end): Friday's bar is not final yet
    from datetime import datetime, timezone
    friday_noon_ny = datetime(2026, 12, 11, 17, 0, tzinfo=timezone.utc).timestamp()
    rows = yahoo_comex.parse(read("yahoo_hg_weekend.json"), "HG=F", now=friday_noon_ny)
    assert rows[-1].as_of_date == "2026-12-10"


def test_yahoo_daily_request_uses_a_range_yahoo_still_serves(monkeypatch):
    # 2026-12-31: "5d" came back without prices; validRanges was 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max
    urls = []

    class Reply:
        text = read("yahoo_hg.json")
    monkeypatch.setattr(yahoo_comex.http_client, "get", lambda url, **kw: urls.append(url) or Reply)
    assert yahoo_comex.fetch("HG=F")
    assert "range=1mo&" in urls[0]
