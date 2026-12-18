"""Phase 21: fill the FRED Brent gap with Yahoo BZ=F % moves (in memory only)."""
from datetime import datetime, timezone

import pytest

from scrapcast import brent_fill, site_data
from scrapcast import group_data as gd
from tests.test_group_data import card


def rows_of(key, values, unit="USD/bbl", source="x"):
    return {(key, d): {"series_key": key, "as_of_date": d, "value": str(v), "prev_value": "", "contract": "",
                       "unit": unit, "source": source, "source_url": f"{source}-url", "fetched_at": "t"}
            for d, v in values.items()}


def fred(values):
    return rows_of("BRENT_FRED", values, source="fred")


def bz(values):
    return rows_of("BRENT_YAHOO", values, source="yahoo")


def test_no_yahoo_or_no_fred_leaves_rows_unchanged():
    only_fred = fred({"2026-12-08": 90.0})
    assert brent_fill.extend(only_fred) == only_fred
    only_bz = bz({"2026-12-08": 80.0})
    assert brent_fill.extend(only_bz) == only_bz


def test_fill_uses_yahoo_percent_move_not_its_level():
    rows = {**fred({"2026-12-05": 88.0, "2026-12-08": 90.0}),
            **bz({"2026-12-08": 80.0, "2026-12-09": 84.0, "2026-12-10": 76.0})}
    out = brent_fill.extend(rows)
    assert float(out[("BRENT_FRED", "2026-12-09")]["value"]) == pytest.approx(94.5)      # 90 x 84/80 (+5%)
    assert float(out[("BRENT_FRED", "2026-12-10")]["value"]) == pytest.approx(85.5)      # 90 x 76/80 (-5%)
    assert out[("BRENT_FRED", "2026-12-09")]["source"] == "yahoo-fill"
    assert out[("BRENT_FRED", "2026-12-08")]["value"] == "90.0"                           # real FRED untouched
    assert ("BRENT_FRED", "2026-12-09") not in rows                                       # input not changed


def test_real_fred_day_always_wins_over_yahoo():
    rows = {**fred({"2026-12-08": 90.0, "2026-12-09": 91.0}), **bz({"2026-12-08": 80.0, "2026-12-09": 84.0})}
    out = brent_fill.extend(rows)
    assert out[("BRENT_FRED", "2026-12-09")]["value"] == "91.0" and out[("BRENT_FRED", "2026-12-09")]["source"] == "fred"


def test_anchor_on_earlier_yahoo_day_but_not_too_old():
    near = {**fred({"2026-12-08": 90.0}), **bz({"2026-12-05": 80.0, "2026-12-09": 88.0})}     # 3 days back: ok
    assert float(brent_fill.extend(near)[("BRENT_FRED", "2026-12-09")]["value"]) == pytest.approx(99.0)
    far = {**fred({"2026-12-08": 90.0}), **bz({"2026-12-04": 80.0, "2026-12-09": 88.0})}      # 4 days back: no fill
    assert brent_fill.extend(far) == far


def test_filled_after_names_fred_last_real_day_only_when_a_used_day_is_filled():
    out = brent_fill.extend({**fred({"2026-12-08": 90.0}), **bz({"2026-12-08": 80.0, "2026-12-09": 84.0})})
    assert brent_fill.filled_after(out, "BRENT_FRED", ["2026-12-08", "2026-12-09"]) == "2026-12-08"
    assert brent_fill.filled_after(out, "BRENT_FRED", ["2026-12-08"]) is None
    assert brent_fill.filled_after(out, "LME_AL_3M", ["2026-12-08", "2026-12-09"]) is None   # other groups: no note


def test_nhot_card_gets_a_number_instead_of_unknown(tmp_path):
    now = datetime(2026, 12, 18, 3, 0, tzinfo=timezone.utc)                                  # 10:00 on 18/12 VN
    rows = {**fred({f"2026-12-{d:02d}": 90.0 for d in range(1, 9)}),                          # FRED stops 08/12
            **bz({f"2026-12-{d:02d}": (80.0 if d <= 12 else 76.0) for d in range(1, 18)})}   # BZ=F -5% from 13/12
    series = {"Nhớt": [("2026-12-12", 11.5)]}
    before = site_data.build(series, [], rows, tmp_path / "a.csv", now)["items"][0]["since_last"]
    assert before["pct"] is None                                                             # the old "?"
    after = site_data.build(series, [], brent_fill.extend(rows), tmp_path / "b.csv", now)["items"][0]["since_last"]
    assert after["pct"] == pytest.approx(-5.0) and after["signal"] == -1
    assert after["filled_after"] == "2026-12-08"
    al = {**brent_fill.extend(rows), **{("LME_AL_3M", d): {**v, "series_key": "LME_AL_3M", "unit": "USD/t"}
                                        for (k, d), v in rows.items() if k == "BRENT_YAHOO"}}
    nhom = site_data.build({"Nhôm": [("2026-12-12", 53.0)]}, [], al, tmp_path / "c.csv", now)["items"][0]["since_last"]
    assert nhom["pct"] == pytest.approx(-5.0) and nhom["filled_after"] is None             # same dates, not Brent


def test_outlook_why_says_the_number_is_temporary():
    c = card("Nhớt", [("2026-12-12", 11.5)], pct=-2.6, driver="BRENT_FRED")
    c["since_last"]["filled_after"] = "2026-12-15"
    o = gd.outlook(c, "Dầu Brent", 5, "2026-12-18")
    assert o["fill_note"] == "số sau 15/12 tạm tính theo Yahoo BZ=F, EIA chưa ra"
    assert o["why"].endswith("(số sau 15/12 tạm tính theo Yahoo BZ=F, EIA chưa ra)")
    plain = gd.outlook(card("Nhớt", [("2026-12-12", 11.5)], pct=-2.6, driver="BRENT_FRED"), "Dầu Brent", 5, "2026-12-18")
    assert "fill_note" not in plain
