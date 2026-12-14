from datetime import datetime, timezone

import pytest

from scrapcast import site_data


def world_rows(values: dict[str, float], key="LME_AL_3M", unit="USD/t"):
    return {(key, d): {"value": str(v), "prev_value": "", "contract": "", "unit": unit} for d, v in values.items()}


def dec(start, end, fn):
    return {f"2026-12-{d:02d}": fn(d) for d in range(start, end + 1)}


NOW = datetime(2026, 12, 20, 3, 0, tzinfo=timezone.utc)      # 10:00 on 12-20 in Vietnam


def test_indexed_uses_value_on_or_before_start():
    pts = [("2026-12-01", 50.0), ("2026-12-03", 100.0), ("2026-12-05", 110.0)]
    assert site_data._indexed(pts, "2026-12-04") == [("2026-12-01", 50.0), ("2026-12-03", 100.0), ("2026-12-05", 110.0)]
    assert site_data._indexed(pts, "2026-11-01")[0] == ("2026-12-01", 100.0)   # nothing before -> first value


def test_card_shows_world_move_since_last_yard_price(tmp_path):
    rows = world_rows(dec(1, 19, lambda d: 100.0 if d < 15 else 97.0))          # -3% from 12-15
    data = site_data.build({"Nhôm": [("2026-12-10", 52.0)]}, [], rows, tmp_path / "log.csv", NOW)
    card = data["items"][0]
    assert card["last_price"] == 52.0 and card["last_day"] == "2026-12-10"
    assert card["since_last"]["pct"] == pytest.approx(-3.0) and card["since_last"]["signal"] == -1
    assert card["since_last"]["latest"] == {"day": "2026-12-19", "value": 97.0, "unit": "USD/t", "vnd": None}
    assert card["chart"]["yard"] == [("2026-12-10", 100.0)]
    assert card["chart"]["world"]["LME_AL_3M"][-1] == ("2026-12-19", 97.0)


def test_small_move_has_no_signal_and_unknown_stays_unknown(tmp_path):
    rows = world_rows(dec(1, 19, lambda d: 100.0 if d < 15 else 99.0))          # -1%
    card = site_data.build({"Nhôm": [("2026-12-10", 52.0)]}, [], rows, tmp_path / "l.csv", NOW)["items"][0]
    assert card["since_last"]["signal"] == 0
    old = world_rows(dec(1, 5, lambda d: 100.0))                                 # data stops 12-05
    card = site_data.build({"Nhôm": [("2026-12-10", 52.0)]}, [], old, tmp_path / "l.csv", NOW)["items"][0]
    assert card["since_last"]["pct"] is None and card["since_last"]["signal"] == 0 and card["since_last"]["reason"]


def test_chart_skips_series_that_start_after_first_yard_date(tmp_path):
    rows = world_rows(dec(1, 19, lambda d: 100.0))
    rows.update(world_rows(dec(15, 19, lambda d: 20000.0), key="SHFE_AL", unit="CNY/t"))   # starts later
    card = site_data.build({"Nhôm": [("2026-12-10", 52.0)]}, [], rows, tmp_path / "l.csv", NOW)["items"][0]
    assert set(card["chart"]["world"]) == {"LME_AL_3M"}


def test_price_posted_today_is_not_a_collector_gap(tmp_path):
    rows = world_rows(dec(1, 19, lambda d: 100.0))                              # last world close 12-19
    card = site_data.build({"Nhôm": [("2026-12-20", 52.0)]}, [], rows, tmp_path / "l.csv", NOW)["items"][0]
    assert card["since_last"]["pct"] == 0.0 and "gap" not in card["since_last"]["reason"]


def test_item_without_driver_gets_a_plain_card(tmp_path):
    card = site_data.build({"Inox 304": [("2026-12-10", 40.0)]}, [], {}, tmp_path / "l.csv", NOW)["items"][0]
    assert card["driver"] is None and "since_last" not in card


def test_source_status_fresh_late_failed_and_skips_dont_hide_results(tmp_path):
    log = tmp_path / "log.csv"
    log.write_text("run_at,source,status,rows,detail\n"
                   "2026-12-20T00:00:00+00:00,vietcombank,OK,2,\n"
                   "2026-12-20T00:01:00+00:00,vietcombank,SKIPPED,0,\n"
                   "2026-12-17T00:00:00+00:00,fred:brent,OK,1,\n"
                   "2026-12-20T00:00:00+00:00,yahoo:HG=F,FAILED,0,x\n"
                   "2026-12-19T00:00:00+00:00,shfe:2026-12-18,OK,4,\n", encoding="utf-8")
    status = {s["source"]: (s["status"], s["state"]) for s in site_data.source_status(log, NOW)}
    assert status["vietcombank"] == ("OK", "fresh")          # later SKIPPED does not hide the real result
    assert status["fred:brent"] == ("OK", "late")            # 75 h old
    assert status["yahoo:HG=F"] == ("FAILED", "failed")
    assert status["shfe"] == ("OK", "fresh")


def test_source_status_groups_vietcombank_days_into_one_row(tmp_path):
    log = tmp_path / "log.csv"
    log.write_text("run_at,source,status,rows,detail\n"
                   "2026-12-19T00:00:00+00:00,vietcombank,OK,2,\n"                 # old XML entry
                   "2026-12-20T00:00:00+00:00,vietcombank:2026-12-18,OK,2,\n"
                   "2026-12-20T00:00:05+00:00,vietcombank:2026-12-19,PARTIAL,1,missing=CNYVND_VCB_SELL\n",
                   encoding="utf-8")
    status = [(s["source"], s["status"]) for s in site_data.source_status(log, NOW)]
    assert status == [("vietcombank", "PARTIAL")]              # one row, latest day wins


def test_signal_uses_the_rounded_value_shown_on_the_page(tmp_path):
    rows = world_rows(dec(1, 19, lambda d: 100.0 if d < 15 else 98.04))         # -1.96% -> shown as -2.0%
    card = site_data.build({"Nhôm": [("2026-12-10", 52.0)]}, [], rows, tmp_path / "l.csv", NOW)["items"][0]
    assert card["since_last"]["pct"] == -2.0 and card["since_last"]["signal"] == -1


def test_shfe_chart_line_ignores_contract_roll():
    from scrapcast.world_moves import Point
    pts = [Point("2026-12-01", 3000, 3000, "2705"), Point("2026-12-02", 3000, 3000, "2705"),
           Point("2026-12-03", 3090, 3090, "2710")]                               # roll +3%, no real move
    # flat across the roll, and back-adjusted: the latest point is the real latest settlement
    assert [v for _, v in site_data._chained_levels(pts)] == [3090, 3090, 3090]


def test_latest_value_in_vnd_when_fx_exists_and_skipped_rows_only_counted(tmp_path):
    rows = world_rows(dec(1, 19, lambda d: 2000.0))
    rows[("USDVND_VCB_SELL", "2026-12-18")] = {"value": "26000"}
    data = site_data.build({"Nhôm": [("2026-12-10", 52.0)]}, ["row 9: skipped (secret text)"], rows,
                           tmp_path / "l.csv", NOW)
    assert data["items"][0]["since_last"]["latest"]["vnd"] == 52000             # 2000 USD/t * 26000 / 1000
    assert data["skipped_count"] == 1 and "secret text" not in str(data)
    assert data["today"] == "2026-12-20"


def test_unit_for_oil_is_litre(tmp_path):
    card = site_data.build({"Nhớt": [("2026-12-10", 11.7)]}, [], {}, tmp_path / "l.csv", NOW)["items"][0]
    assert card["unit"] == "nghìn đ/lít"


# ---- phase 18: base day = last yard price change, max BASE_MAX_DAYS (14) back ----
def test_base_day_skips_repeat_quotes_back_to_the_last_change():
    yard = [("2026-11-30", 51.0), ("2026-12-05", 53.0), ("2026-12-11", 53.0), ("2026-12-12", 53.0)]
    assert site_data.base_day(yard, "2026-12-13") == ("2026-12-05", "change")


def test_base_day_noise_under_half_percent_is_not_a_change():
    yard = [("2026-12-01", 50.0), ("2026-12-05", 53.0), ("2026-12-08", 53.2), ("2026-12-10", 53.0)]
    assert site_data.base_day(yard, "2026-12-13") == ("2026-12-05", "change")


def test_base_day_last_quote_is_the_change():
    yard = [("2026-12-05", 53.0), ("2026-12-12", 52.0)]
    assert site_data.base_day(yard, "2026-12-13") == ("2026-12-12", "change")
    assert site_data.base_day(yard, "2026-12-12") == ("2026-12-12", "change")   # quoted today


def test_base_day_never_changed_is_the_first_quote():
    yard = [("2026-12-05", 21.5), ("2026-12-10", 21.5), ("2026-12-12", 21.5)]
    assert site_data.base_day(yard, "2026-12-13") == ("2026-12-05", "first")
    assert site_data.base_day([("2026-12-12", 8.0)], "2026-12-13") == ("2026-12-12", "first")


def test_base_day_capped_14_days_back():
    yard = [("2026-11-01", 50.0), ("2026-11-20", 53.0), ("2026-12-12", 53.0)]
    assert site_data.base_day(yard, "2026-12-13") == ("2026-11-29", "cap")
    assert site_data.base_day(yard, "2026-12-04") == ("2026-11-20", "change")   # exactly 14 days back: not capped
