"""Group page data (phase 09): groups, main item, outlook per horizon, period stats."""
import pytest

from scrapcast import config
from scrapcast import group_data as gd
from scrapcast.world_moves import Point

TODAY = "2026-12-11"


def test_every_item_is_in_exactly_one_group_with_one_driver():
    grouped = [item for _, _, items in config.ITEM_GROUPS for item in items]
    assert sorted(grouped) == sorted(config.ITEM_DRIVERS)                  # all items, none twice
    for key, _, items in config.ITEM_GROUPS:
        assert len({config.ITEM_DRIVERS[i][0] for i in items}) == 1, key   # one world driver per group
    assert len({key for key, _, _ in config.ITEM_GROUPS}) == len(config.ITEM_GROUPS)


def card(item, yard, pct=0.0, reason="", lag=None, win=(0, 0), changes=0, driver="LME_AL_3M", intervals=()):
    return {"item": item, "slug": item.lower(), "unit": "nghìn đ/kg", "driver": driver, "yard": [list(q) for q in yard],
            "last_day": yard[-1][0], "since_last": {"pct": pct, "fx_included": True, "reason": reason, "signal": 0},
            "evidence": {"changes": changes, "lag": lag, "window_match": list(win)},
            "intervals": list(intervals), "horizon_scores": {}}


def test_vietnamese_number_format():
    assert gd.num(1.6) == "1,6" and gd.num(12265.0, 0) == "12.265" and gd.num(2.0) == "2" and gd.num(None) == "?"
    assert gd.signed(-13.24) == "−13,2%" and gd.signed(0.04) == "0%" and gd.signed(2.26) == "+2,3%"
    assert gd.dm("2026-12-05") == "05/12"


def test_main_item_is_most_quoted_and_first_on_ties():
    a = card("A", [("2026-12-01", 10)])
    b = card("B", [("2026-12-01", 10), ("2026-12-02", 11)])
    c = card("C", [("2026-12-01", 10), ("2026-12-03", 11)])
    assert gd.main_item([a, b, c])["item"] == "B"      # B and C both have 2 quotes: B comes first


@pytest.mark.parametrize("pct,lag,h,bucket", [
    (2.5, None, 3, "up"), (-2.0, None, 3, "down"),          # ±2% = signal
    (2.5, {"min": 4, "max": 12, "median": 8}, 3, "watch"),  # signal, but 3 days < shortest past lag
    (2.5, {"min": 4, "max": 12, "median": 8}, 5, "up"),
    (-1.4, None, 3, "lean"), (0.9, None, 3, "quiet"), (None, None, 3, "unknown")])
def test_outlook_buckets(pct, lag, h, bucket):
    reason = "" if pct is not None else "không có dữ liệu thế giới mới trong ngày thường (collector gap?)"
    o = gd.outlook(card("Nhôm", [("2026-12-05", 53)], pct=pct, reason=reason, lag=lag), "Nhôm LME", h, TODAY)
    assert o["bucket"] == bucket
    assert o["dir"] == (0 if bucket in ("quiet", "unknown") else (1 if pct > 0 else -1))


def test_outlook_texts_say_why():
    lag = {"min": 10, "max": 13, "median": 11.5}
    o = gd.outlook(card("Nhôm", [("2026-12-05", 53)], pct=-2.4, lag=lag, win=(2, 3)), "Nhôm LME", 3, TODAY)
    assert o["why"] == ("Nhôm LME giảm 2,4% từ lúc vựa báo giá Nhôm 05/12. Vựa thường đổi sau 10–13 ngày. "
                        "Trước đây đi cùng chiều thế giới 2/3 lần. 3 ngày có thể chưa đủ.")
    assert o["facts"] == {"world": "Nhôm LME ↓ 2,4% từ 05/12", "fx": "", "lag": "10–13 ngày", "hist": "cùng chiều 2/3"}
    # with the USD / FX split: the why sentence says what part is the exchange rate
    c = card("Nhôm", [("2026-12-05", 53)], pct=-1.4, lag=lag)
    c["since_last"].update(pct_src=-1.6, fx_pct=0.2)
    o = gd.outlook(c, "Nhôm LME", 3, TODAY, "USD")
    assert o["facts"]["fx"] == "USD −1,6% · tỷ giá +0,2%"
    assert o["why"].startswith("Nhôm LME giảm 1,4% theo VND (USD −1,6% · tỷ giá +0,2%) từ lúc vựa báo giá Nhôm 05/12.")
    fresh = gd.outlook(card("Sắt", [(TODAY, 8.1)], pct=0.0, reason="không có phiên giao dịch nào ở giữa"),
                       "Thép SHFE", 3, TODAY)
    assert fresh["quiet"] == "vựa vừa báo giá hôm nay (11/12)"
    oil = gd.outlook(card("Nhớt", [("2026-12-09", 12)], pct=None, driver="BRENT_FRED",
                          reason="không có dữ liệu thế giới mới trong ngày thường (collector gap?)"), "Dầu Brent", 3, TODAY)
    assert oil["quiet"] == "chưa đo được: chưa có phiên Dầu Brent nào sau lúc vựa báo giá 09/12 (EIA ra số theo tuần)"


def test_yard_index_uses_median_of_items_requoted_that_day():
    a = card("A", [("2026-12-01", 100), ("2026-12-03", 110)])     # +10%
    b = card("B", [("2026-12-01", 50), ("2026-12-03", 51)])       # +2%
    c = card("C", [("2026-12-03", 70)])                           # first quote: not a change
    idx = gd.yard_index([a, b, c])
    assert idx[0] == ("2026-12-01", 100.0, None)
    assert idx[1][2] == pytest.approx(6.0) and idx[1][1] == pytest.approx(106.0)


def test_yard_change_from_first_quote_inside_and_none_for_one_quote():
    idx = [("2026-12-05", 100.0, None), ("2026-12-09", 103.0, 3.0)]
    assert gd._yard_change(idx, "2026-12-01", TODAY) == (3.0, "2026-12-05")      # no quote before the start
    assert gd._yard_change(idx, "2026-12-06", TODAY) == (3.0, None)              # carried in from 12-05
    assert gd._yard_change(idx[:1], "2026-12-01", TODAY) == (None, "2026-12-05")  # one quote: nothing to compare


def test_world_change_starts_late_when_series_starts_inside_the_period():
    pts = [Point(f"2026-12-{d:02d}", v, unit="USD/t") for d, v in [(7, 100), (8, 101), (9, 102), (10, 103)]]
    w = gd._world_change(pts, "LME_AL_3M", "2026-11-01", "2026-12-10", rows={})
    assert w["world_from"] == "2026-12-07" and w["world_pct"] == pytest.approx(3.0)
    assert w["world_fx"] is False and w["world_src_pct"] is None        # no FX rows: not in VND, no split
    w = gd._world_change(pts, "LME_AL_3M", "2026-12-07", "2026-12-10", rows={})
    assert (w["world_pct"], w["world_from"]) == (pytest.approx(3.0), None)


def test_world_change_splits_usd_and_exchange_rate():
    pts = [Point(f"2026-12-{d:02d}", v, unit="USD/t") for d, v in [(7, 100), (8, 101), (9, 102), (10, 103)]]
    fx = {("USDVND_VCB_SELL", "2026-12-07"): {"value": "26000"}, ("USDVND_VCB_SELL", "2026-12-10"): {"value": "26260"}}
    w = gd._world_change(pts, "LME_AL_3M", "2026-12-07", "2026-12-10", rows=fx)
    assert w["world_fx"] and w["world_src_pct"] == pytest.approx(3.0) and w["world_fx_pct"] == pytest.approx(1.0)
    assert w["world_pct"] == pytest.approx((1.03 * 1.01 - 1) * 100, abs=0.01)   # (1 + vnd) = (1 + usd)(1 + fx)
    assert gd.fx_note(-8.22, 1.32, "USD") == "USD −8,2% · tỷ giá +1,3%" and gd.fx_note(None, None, "USD") == ""


def test_chart_summary_direction_and_single_quote():
    world = {"points": [["2026-12-01", 100.0], ["2026-12-05", 95.0], ["2026-12-10", 90.0]]}
    two = card("Nhớt", [("2026-12-01", 10.0), ("2026-12-09", 11.0)])
    s = gd.chart_summary(two, world, "2026-12-01", "2026-12-11")
    assert s["quotes"] == 1 and s["yard_pct"] == pytest.approx(10.0) and s["world_pct"] == pytest.approx(-10.0)
    assert s["direction"] == "opp" and s["world_from"] is None
    flat = gd.chart_summary(card("Bình", [("2026-12-01", 22.0), ("2026-12-09", 22.0)]), world, "2026-12-01", "2026-12-11")
    assert flat["direction"] == "yard_flat"                       # world −10%, yard 0%: not "ngược chiều"
    one = gd.chart_summary(card("Sắt", [("2026-12-10", 8.1)]), world, "2026-12-01", "2026-12-11")
    assert one["yard_first"] == 8.1 and one["yard_pct"] is None and one["direction"] is None


def test_bands_classify_each_interval():
    ivs = [{"prev_day": "2026-12-01", "day": "2026-12-05", "world_pct": 2.0, "change_pct": 1.5},
           {"prev_day": "2026-12-05", "day": "2026-12-09", "world_pct": 2.0, "change_pct": -1.5},
           {"prev_day": "2026-12-09", "day": "2026-12-10", "world_pct": 0.5, "change_pct": 3.0},
           {"prev_day": "2026-12-10", "day": "2026-12-11", "world_pct": None, "change_pct": 3.0}]
    ivs.append({"prev_day": "2026-12-11", "day": "2026-12-12", "world_pct": 2.2, "change_pct": 0.0})
    # world "?" stays unknown (never "chưa có tín hiệu"); a flat yard is not "ngược chiều"
    assert [b["kind"] for b in gd._bands(card("X", [("2026-12-11", 1)], intervals=ivs))] == \
        ["same", "opp", "flat", "unknown", "yard_flat"]


FLAT_GAP = "giá thế giới cần đổi 2% (tăng hoặc giảm) so với lúc vựa báo giá 05/12 mới có dự kiến tăng/giảm"


@pytest.mark.parametrize("pct,text", [
    (-1.7, "còn 0,3% nữa là ↓ giảm (so với lúc vựa báo giá 05/12)"), (0.4, "còn 1,6% nữa là ↑ tăng (so với lúc vựa báo giá 05/12)"),
    (0.0, FLAT_GAP), (0.04, FLAT_GAP), (-1.97, "chỉ còn dưới 0,1% nữa là ↓ giảm (so với lúc vựa báo giá 05/12)"),
    (-2.0, ""), (2.6, ""), (None, "")])
def test_threshold_gap(pct, text):
    # phase 16: "how far from a ↑/↓ call" so the user knows whether to look again soon; says what it is measured from
    assert gd.threshold_gap(pct, "2026-12-05") == text
    o = gd.outlook(card("Nhôm", [("2026-12-05", 53)], pct=pct, reason="" if pct is not None else "x"), "Nhôm LME", 3, TODAY)
    assert o["gap"] == text


def test_check_morning_skips_sunday_and_monday():
    # the bot reads the previous weekday's session: new data only on Tue–Sat mornings
    assert gd.check_morning("2026-12-12") == "2026-12-15"        # Sat -> Tue
    assert gd.check_morning("2026-12-14") == "2026-12-15"        # Mon -> Tue
    assert gd.check_morning("2026-12-18") == "2026-12-19"        # Fri -> Sat
    assert gd.check_morning("2026-12-12", 3) == "2026-12-17"     # Tue, Wed, Thu


def _series(step_pct: float, n: int = 100) -> list[list]:
    pts, v = [], 100.0
    for i in range(n):
        pts.append([f"d{i:03d}", v])
        v *= 1 + step_pct / 100
    return pts


def test_sessions_needed_follows_how_fast_the_series_moves():
    assert gd.sessions_needed(_series(2.5), 2.0) == (1, True)      # every session moves 2,5%
    assert gd.sessions_needed(_series(0.7), 2.0) == (3, True)      # 0,7% a session: 3 sessions ≈ 2,1%
    assert gd.sessions_needed(_series(0.1), 2.0) == (5, False)     # never reaches 2% within a week
    assert gd.sessions_needed(_series(0.7, 10), 2.0) == (1, True)  # too little history: look soon


def test_recheck_texts():
    slow, mid = _series(0.1), _series(0.7)
    assert gd.recheck(0.0, "LME_AL_3M", mid, "2026-12-12") == {
        "day": "2026-12-17", "when": "sáng thứ Năm 17/12", "text": "sáng thứ Năm 17/12 — thường cần khoảng 3 phiên thế giới mới đổi thêm 2%"}
    assert gd.recheck(0.0, "LME_PB_3M", slow, "2026-12-12") == {
        "day": "2026-12-19", "when": "sáng thứ Bảy 19/12", "text": "sáng thứ Bảy 19/12 — giá thế giới này đổi chậm, ít khi đủ 2% trong 5 phiên"}
    assert gd.recheck(-1.7, "LME_AL_3M", slow, "2026-12-12")["text"] == "sáng thứ Ba 15/12 — đã sát ngưỡng 2%"
    assert gd.recheck(2.4, "LME_AL_3M", slow, "2026-12-15")["text"] == "sáng thứ Tư 16/12 — đang có tín hiệu, nên xem mỗi sáng"
    assert gd.recheck(None, "LME_AL_3M", mid, "2026-12-12")["text"] == "sáng thứ Ba 15/12 (đang thiếu giá thế giới)"
    assert gd.recheck(0.5, "BRENT_FRED", mid, "2026-12-12") == {
        "day": None, "when": "", "text": "sau lần EIA ra số Brent tới (theo tuần, thường giữa tuần)"}
    assert gd.recheck(1.6, "LME_AL_3M", _series(0.5), "2026-12-12")["day"] == "2026-12-15"   # gap 0,4% but already ≥ 1%


def test_collector_gap_is_not_reworded_as_normal_for_metals():
    gap = "không có dữ liệu thế giới mới trong ngày thường (collector gap?)"
    o = gd.outlook(card("Nhôm", [("2026-12-05", 53)], pct=None, reason=gap), "Nhôm LME", 3, TODAY)
    assert o["quiet"] == "chưa đo được: thiếu giá Nhôm LME ngày thường gần đây (có thể lỗi thu thập)"


def test_one_late_session_is_named_instead_of_blaming_the_collector():      # phase 22
    late = "chưa có giá phiên 24/12 (nguồn ra chậm)"
    o = gd.outlook(card("Nhôm", [("2026-12-05", 53)], pct=None, reason=late), "Nhôm LME", 3, TODAY)
    assert o["quiet"] == "chưa đo được: Nhôm LME chưa có giá phiên 24/12 (nguồn ra chậm)" and o["bucket"] == "unknown"
    oil = gd.outlook(card("Nhớt", [("2026-12-09", 12)], pct=None, driver="BRENT_FRED", reason=late), "Dầu Brent", 3, TODAY)
    assert oil["quiet"].endswith("(EIA ra số theo tuần)")              # Brent keeps its own weekly note


def test_flat_world_move_has_a_flat_arrow():
    # 12-11: "Nhôm LME ↑ 0%" right after a quote looked like a rise
    o = gd.outlook(card("Nhôm", [("2026-12-11", 53)], pct=0.0, reason="không có phiên giao dịch nào ở giữa"), "Nhôm LME", 1, TODAY)
    assert o["facts"]["world"] == "Nhôm LME → 0% từ 11/12" and o["label"] == "→ Chưa có tín hiệu"
    up = gd.outlook(card("Nhôm", [("2026-12-05", 53)], pct=0.3), "Nhôm LME", 1, TODAY)
    assert up["facts"]["world"] == "Nhôm LME ↑ 0,3% từ 05/12"


# ---- phase 18: measured from the last price CHANGE (max 14 days back), lag range ----
def _c18(pct, kind, base, cross=None, lag=None, yard=(("2026-11-30", 51), ("2026-12-05", 53), ("2026-12-12", 53))):
    c = card("Nhôm", list(yard), pct=pct, lag=lag)
    c["since_last"].update(base_day=base, base_kind=kind, cross_day=cross)
    return c


def test_outlook_says_it_is_measured_from_the_last_change():
    lag = {"min": 10, "max": 13, "median": 11.5, "n": 2}
    o = gd.outlook(_c18(-3.1, "change", "2026-12-05", "2026-12-12", lag), "Nhôm LME", 10, "2026-12-13")
    assert o["bucket"] == "down"
    assert o["facts"]["world"] == "Nhôm LME ↓ 3,1% từ 05/12"
    assert o["expect"] == "vựa có thể đổi khoảng 22/12–25/12 (độ trễ đo từ 2 lần)"
    assert o["expect_days"] == ["2026-12-22", "2026-12-25"]
    assert o["why"].startswith("Nhôm LME giảm 3,1% từ lúc vựa đổi giá Nhôm 05/12. Vựa thường đổi sau 10–13 ngày → "
                               "vựa có thể đổi khoảng 22/12–25/12 (độ trễ đo từ 2 lần).")


@pytest.mark.parametrize("kind,base,text", [
    ("change", "2026-12-05", "còn 0,3% nữa là ↓ giảm (so với lúc vựa đổi giá 05/12)"),
    ("first", "2026-12-05", "còn 0,3% nữa là ↓ giảm (so với lần vựa báo giá đầu tiên 05/12)"),
    ("cap", "2026-11-29", "còn 0,3% nữa là ↓ giảm (so với 29/11, 14 ngày trước)")])
def test_gap_and_quiet_say_the_base(kind, base, text):
    o = gd.outlook(_c18(-1.7, kind, base), "Nhôm LME", 10, "2026-12-13")
    assert o["gap"] == text and o["expect"] == ""
    q = gd.outlook(_c18(0.4, kind, base), "Nhôm LME", 10, "2026-12-13")
    assert q["quiet"] == "thế giới đổi dưới 1% từ " + gd.base_phrase({"base_day": base, "base_kind": kind}, "2026-12-12")


def test_quiet_today_says_changed_or_quoted():
    c = _c18(0.0, "change", "2026-12-13", yard=(("2026-12-05", 53), ("2026-12-13", 52)))
    c["since_last"]["reason"] = "không có phiên giao dịch nào ở giữa"
    assert gd.outlook(c, "Nhôm LME", 10, "2026-12-13")["quiet"] == "vựa vừa đổi giá hôm nay (13/12)"


def test_expect_range_needs_a_cross_day_and_a_measured_lag():
    lag = {"min": 1, "max": 2, "median": 1.5, "n": 3}
    assert gd.expect_range({"cross_day": "2026-12-10"}, lag) == "vựa có thể đổi khoảng 11/12–12/12 (độ trễ đo từ 3 lần)"
    assert gd.expect_range({"cross_day": "2026-12-10"}, {"min": 10, "max": 10, "median": 10}) == "vựa có thể đổi khoảng 20/12"
    assert gd.expect_range({"cross_day": None}, lag) == ""
    assert gd.expect_range({"cross_day": "2026-12-10"}, None) == ""


def test_rat_manh_and_recheck_ignore_sessions_before_stats_from():
    # phase 20: 2025 sessions are for the charts only; wild 2025 moves must not change the forecast numbers
    from datetime import date, timedelta
    days = [(date(2025, 6, 1) + timedelta(days=i)).isoformat() for i in range(400)]
    calm = [[d, 100.0 * (1.001 ** i)] for i, d in enumerate(days)]
    wild = [[d, v * (3.0 if (i % 2 and d < "2026-01-01") else 1.0)] for i, (d, v) in enumerate(calm)]
    only_2026 = [p for p in calm if p[0] >= "2026-01-01"]
    assert gd.strong_line(wild) == gd.strong_line(only_2026) == gd.strong_line(calm)
    assert gd.strong_line(wild)["from"] >= "2026-01-01"
    assert gd.sessions_needed(wild, 2.0) == gd.sessions_needed(only_2026, 2.0)
