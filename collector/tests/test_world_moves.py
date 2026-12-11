import pytest

from scrapcast import world_moves as wm
from scrapcast.world_moves import Point


def plain(values, start=1, unit="USD/t"):
    return [Point(f"2026-12-{d:02d}", v, unit=unit) for d, v in zip(range(start, start + len(values)), values)]


def test_plain_move_uses_values_known_before_each_day():
    pts = plain([100, 102, 104, 98])          # 12-01..12-04
    m = wm.move(pts, "2026-12-02", "2026-12-04")
    # base = last before 12-02 = 12-01 (100); end = last before 12-04 = 12-03 (104)
    assert m.pct == pytest.approx(4.0) and [d for d, _ in m.path] == ["2026-12-02", "2026-12-03"]


def test_no_look_ahead_same_day_value_is_not_used():
    pts = plain([100, 100, 150])
    assert wm.move(pts, "2026-12-02", "2026-12-03").pct == pytest.approx(0.0)


def test_shfe_roll_day_is_not_a_price_move():
    # 2701 flat at 21000; main contract rolls to 2702 which trades 2% lower; 2702 itself flat
    pts = [Point("2026-12-01", 21000, 21000, "2701", "CNY/t"),
           Point("2026-12-02", 21000, 21000, "2701", "CNY/t"),
           Point("2026-12-03", 20580, 20580, "2702", "CNY/t"),     # roll: raw ratio would be -2%
           Point("2026-12-04", 20580, 20580, "2702", "CNY/t")]
    assert wm.move(pts, "2026-12-02", "2026-12-05", chained=True).pct == pytest.approx(0.0)
    raw = (20580 / 21000 - 1) * 100
    assert raw == pytest.approx(-2.0)                               # what a naive diff would report


def test_shfe_chain_compounds_daily_returns():
    pts = [Point("2026-12-01", 100, 100, "2701"), Point("2026-12-02", 110, 100, "2701"),
           Point("2026-12-03", 99, 110, "2701")]
    assert wm.move(pts, "2026-12-02", "2026-12-04", chained=True).pct == pytest.approx(-1.0)


def test_shfe_missing_trading_day_breaks_chain():
    pts = [Point("2026-12-01", 100, 100, "2701"), Point("2026-12-03", 105, 103, "2701")]  # 12-02 missing
    m = wm.move(pts, "2026-12-02", "2026-12-04", chained=True)
    assert m.pct is None and "gap" in m.reason


def test_stale_world_data_gives_none():
    pts = plain([100])                                  # only 12-01
    assert wm.move(pts, "2026-12-02", "2026-12-20").pct is None


def calm_then_spike():
    base = [100 + (i % 2) * 0.5 for i in range(30)]     # calm history
    return [Point(f"d{i:03d}", v) for i, v in enumerate(base + [110])]   # +10% spike on the last day


def test_suspect_spike_flagged_unless_a_cross_check_confirms():
    pts = calm_then_spike()
    flat = [Point(f"d{i:03d}", 50.0) for i in range(31)]
    up = [Point(f"d{i:03d}", 50.0 if i < 30 else 55.0) for i in range(31)]
    assert wm.suspect_days(pts, [flat]) == {"d030"}
    assert wm.suspect_days(pts, [up]) == set()                 # cross-check moved too -> real move


def test_suspect_uses_any_cross_with_data_that_day():
    pts = calm_then_spike()
    shfe_short = [Point("d029", 50.0), Point("d030", 50.0)][:1]       # no data on the spike day
    comex_up = [Point(f"d{i:03d}", 50.0 if i < 30 else 55.0) for i in range(31)]
    assert wm.suspect_days(pts, [shfe_short, comex_up]) == set()      # COMEX confirms
    assert wm.suspect_days(pts, [shfe_short]) == {"d030"}             # nobody confirms -> suspect
    assert wm.suspect_days(pts, []) == set()                          # no cross-check configured


def test_shfe_roll_is_not_a_spike():
    pts = [Point(f"d{i:03d}", 21000.0 + (i % 2) * 20, 21000.0 + ((i + 1) % 2) * 20, "2701") for i in range(30)]
    pts.append(Point("d030", 20370.0, 20370.0, "2702"))               # roll: -3% raw, 0% real
    assert wm.suspect_days(pts, [[Point(f"d{i:03d}", 50.0) for i in range(31)]]) == set()


def test_collector_outage_is_unknown_not_flat():
    pts = plain([100, 100])                                  # data stops on 12-02 (Wed)
    m = wm.move(pts, "2026-12-03", "2026-12-07")             # yard Thu -> Mon, Thu/Fri missing
    assert m.pct is None and "collector gap" in m.reason


def test_weekend_with_no_data_is_flat():
    pts = plain([100, 100, 100, 100, 100], start=1)          # Tue 12-01 .. Sat 12-05 (Fri 12-04 last weekday)
    pts = [p for p in pts if p.day <= "2026-12-04"]
    assert wm.move(pts, "2026-12-05", "2026-12-07").pct == 0.0   # Sat -> Mon: only weekend between


def test_shfe_roll_after_missing_day_is_unknown():
    pts = [Point("2026-12-01", 21000, 21000, "2701", "CNY/t"),
           Point("2026-12-03", 20580, 20580, "2702", "CNY/t")]       # 12-02 missing AND contract rolled
    m = wm.move(pts, "2026-12-02", "2026-12-04", chained=True)
    assert m.pct is None and "roll" in m.reason


def test_stale_limit_is_five_days():
    pts = plain([100, 101])                                  # 12-01, 12-02
    assert wm.last_index_before(pts, "2026-12-07") == 1      # 5 days after 12-02
    assert wm.last_index_before(pts, "2026-12-08") is None   # 6 days


def test_fx_applies_to_every_path_day():
    pts = plain([100, 101, 102])                             # 12-01..12-03
    fx_rows = {("USDVND_VCB_SELL", d): {"value": v} for d, v in
               [("2026-12-01", "26000"), ("2026-12-02", "26260"), ("2026-12-03", "26520")]}
    m = wm.move(pts, "2026-12-02", "2026-12-04", fx_rows=fx_rows)
    assert m.fx_included
    assert m.path[0][1] == pytest.approx((1.01 * 1.01 - 1) * 100)    # USD +1%, FX +1%
    assert m.pct == m.path[-1][1]


def test_fx_is_included_when_both_rates_exist():
    pts = plain([100, 100, 100])
    fx_rows = {("USDVND_VCB_SELL", "2026-12-01"): {"value": "26000"},
               ("USDVND_VCB_SELL", "2026-12-02"): {"value": "26260"}}
    m = wm.move(pts, "2026-12-02", "2026-12-03", fx_rows=fx_rows)
    assert m.fx_included and m.pct == pytest.approx(1.0)
    m2 = wm.move(pts, "2026-12-02", "2026-12-03", fx_rows={})
    assert not m2.fx_included and m2.pct == pytest.approx(0.0)


def test_no_session_in_between_counts_as_fx_included_when_a_rate_exists():
    pts = plain([100])                                       # only 12-01; yard quoted 12-02, checked 12-02
    fx_rows = {("USDVND_VCB_SELL", "2026-12-01"): {"value": "26000"}}
    m = wm.move(pts, "2026-12-02", "2026-12-02", fx_rows=fx_rows)
    assert m.pct == 0.0 and m.fx_included and m.reason == "không có phiên giao dịch nào ở giữa"
    assert not wm.move(pts, "2026-12-02", "2026-12-02", fx_rows={}).fx_included     # no rate → still flagged
    assert not wm.move(pts, "2026-12-02", "2026-12-02").fx_included                  # no FX data passed
