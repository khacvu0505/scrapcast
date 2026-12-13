import pytest

from scrapcast import group_data as gd
from scrapcast import history

# world LME_AL_3M, one value per day 12-01..12-12 (every day, so no "collector gap")
VALUES = [100, 100, 101, 103, 103, 104, 104, 102, 101, 100, 100, 100]
ROWS = {("LME_AL_3M", f"2026-12-{d:02d}"): {"value": str(v), "unit": "USD/t"} for d, v in enumerate(VALUES, 1)}


def main(yard, item="Nhôm"):
    return {"item": item, "driver": "LME_AL_3M", "crosses": [], "yard": [list(q) for q in yard]}


def log(day, base_day, pct, item="Nhôm"):
    return {"date": day, "item": item, "world_pct": "" if pct is None else str(pct), "last_yard_day": base_day}


def test_each_morning_uses_the_last_quote_before_it_and_no_look_ahead():
    calls = history.mornings(main([("2026-12-02", 50), ("2026-12-06", 55)]), ROWS, "2026-12-10", [], None)
    # 12-03: base 12-02 -> world from the session before 12-02 (12-01 = 100) to the last one before 12-03 (12-02 = 100)
    assert calls["2026-12-03"]["pct"] == 0 and calls["2026-12-03"]["base_day"] == "2026-12-02"
    # 12-05: 100 -> 103 (12-04); the 12-05 value is not known yet that morning
    assert calls["2026-12-05"]["pct"] == 3.0 and calls["2026-12-05"]["level"] == "up"
    # the next quote's own morning still belongs to the old mốc (the yard quotes later in the day)
    assert calls["2026-12-06"]["base_day"] == "2026-12-02" and calls["2026-12-07"]["base_day"] == "2026-12-06"
    # 12-10: base 12-06 -> 103 (12-05) to 101 (12-09)
    assert calls["2026-12-10"]["pct"] == pytest.approx(-1.9) and calls["2026-12-10"]["level"] == "lean_down"
    assert "2026-12-02" not in calls and "2026-12-11" not in calls


def test_logged_days_keep_what_the_bot_wrote():
    m = main([("2026-12-02", 50), ("2026-12-06", 55)])
    calls = history.mornings(m, ROWS, "2026-12-10", [log("2026-12-05", "2026-12-02", 2.5)], None)
    c = calls["2026-12-05"]
    assert c["logged"] and c["pct"] == 2.5 and c["src"] is None          # differs from the recompute: split dropped
    same = history.mornings(m, ROWS, "2026-12-10", [log("2026-12-05", "2026-12-02", 3.0)], None)["2026-12-05"]
    assert same["logged"] and same["pct"] == 3.0
    # a logged row on another base (Sheet changed since) is not "bot đã ghi"
    other = history.mornings(m, ROWS, "2026-12-10", [log("2026-12-05", "2026-11-30", 9.0)], None)["2026-12-05"]
    assert not other["logged"] and other["pct"] == 3.0


def test_each_quote_is_scored_once_per_horizon_on_the_call_exactly_n_days_before():
    yard = [("2026-12-02", 50), ("2026-12-08", 52), ("2026-12-10", 52)]
    calls = history.mornings(main(yard), ROWS, "2026-12-12", [], None)
    rows = history.score_rows(yard, calls, 3)
    first, second = rows
    # quote 12-08: call of 12-05 (+3% vs 12-02 -> up), yard 50 -> 52 = +4% -> right
    assert first["call_day"] == "2026-12-05" and first["status"] == "scored"
    assert first["yard_pct"] == 4.0 and first["ok"] and first["verdict"] == "✓ Đúng chiều"
    # quote 12-10: call of 12-07 still on mốc 12-02 (+4%, up); yard price then = 50 -> 52 -> right
    assert second["call"]["base_day"] == "2026-12-02" and second["ok"]
    # 10 days before 12-08 is before the first quote: no fallback
    far = history.score_rows(yard, calls, 10)[0]
    assert far["status"] == "none" and far["call"] is None and "trước lần báo giá đầu 02/12" in far["verdict"]
    s = history.summary(rows)
    assert (s["n"], s["right"], s["hold"], s["marks"]) == (2, 2, 0, [True, True])


@pytest.mark.parametrize("level,yard_pct,ok,verdict", [
    ("up", 4.0, True, "✓ Đúng chiều"),
    ("lean_down", 4.0, False, "✗ Sai chiều"),
    ("down", 0.2, False, "✗ Vựa giữ giá"),
    ("quiet", 0.2, True, "✓ Đúng — vựa giữ giá"),
    ("quiet", -3.0, False, "✗ Vựa vẫn đổi"),
])
def test_verdicts(level, yard_pct, ok, verdict):
    call = {"day": "2026-12-05", "base_day": "2026-12-02", "base_price": 100.0, "level": level}
    row = history.score_rows([("2026-12-02", 100.0), ("2026-12-08", 100 + yard_pct)], {"2026-12-05": call}, 3)[0]
    assert (row["ok"], row["verdict"]) == (ok, verdict)


def test_unknown_world_is_not_scored():
    call = {"day": "2026-12-05", "base_day": "2026-12-02", "base_price": 100.0, "level": "unknown"}
    row = history.score_rows([("2026-12-02", 100.0), ("2026-12-08", 110.0)], {"2026-12-05": call}, 3)[0]
    assert row["status"] == "unknown" and history.summary([row])["n"] == 0


def test_waiting_row_follows_the_horizon():
    m = main([("2026-12-02", 50), ("2026-12-06", 55)])
    calls = history.mornings(m, ROWS, "2026-12-10", [], None)
    w = history.waiting(m, ROWS, calls, "2026-12-10", 3)
    # a quote tomorrow (12-11) would be scored on the call of 12-08; today's call gets scored on 12-13
    assert (w["tomorrow"], w["call_day"], w["scored_if"]) == ("2026-12-11", "2026-12-08", "2026-12-13")
    assert w["today_call"]["day"] == "2026-12-10" and w["last_price"] == 55
    # the 12-08 call: 103 (12-05) -> 104 (12-07) = +1,0% -> lean_up; world since that morning: 104 -> 101 = −2,9% -> opposite
    assert w["call"]["level"] == "lean_up"
    assert w["hint"]["pct"] == pytest.approx(-2.9) and w["hint"]["tone"] == "opp"
    assert history.waiting(m, ROWS, calls, "2026-12-10", 10)["call"] is None   # 12-01: before the first quote
    quoted_today = main([("2026-12-02", 50), ("2026-12-10", 55)])
    assert history.waiting(quoted_today, ROWS, history.mornings(quoted_today, ROWS, "2026-12-10", [], None),
                           "2026-12-10", 3) is None


@pytest.mark.parametrize("level,after,tone", [
    ("lean_down", -2.0, "same"), ("up", -2.0, "opp"), ("up", 0.5, "flat"), ("quiet", 1.5, "moved"), ("up", None, "unknown"),
])
def test_world_hint_is_only_a_hint(level, after, tone):
    h = history._hint({"day": "2026-12-08", "level": level}, after)
    assert h["tone"] == tone and h["text"].startswith("thế giới từ sáng 08/12 đến nay")


def test_recent_world_marks_the_mocs_session():
    pts = [[f"2026-12-{d:02d}", v] for d, v in enumerate(VALUES, 1)]
    r = history.recent_world(pts, "2026-12-06")
    assert r["base"] == {"day": "2026-12-05", "value": 103}
    assert len(r["points"]) == 10 and r["points"][-1]["pct"] == pytest.approx(-2.91)
    assert [p for p in r["points"] if p["base"]][0]["day"] == "2026-12-05"
    assert all(p["pct"] is None for p in r["points"] if p["day"] <= "2026-12-05")


def test_strong_line_and_levels():
    flat = [[f"d{i:03d}", 100.0] for i in range(40)]
    assert gd.strong_line(flat) is None                                 # < 60 windows: no "rất mạnh"
    pts = [[f"d{i:03d}", 100.0 * (1.01 ** i)] for i in range(80)]       # every 10-session move ≈ +10,5%
    s = gd.strong_line(pts)
    assert s["pct"] == pytest.approx(10.5, abs=0.1) and s["n"] == 70 and s["window"] == 10
    assert gd.level(None, s) == "unknown" and gd.level(0.9, s) == "quiet" and gd.level(-1.0, s) == "lean_down"
    assert gd.level(2.0, s) == "up" and gd.level(-10.5, s) == "very_down" and gd.level(25, None) == "up"
    assert gd.level_note(-1.4, s, "Nhôm LME").startswith("−1,4% → nhẹ. Nhẹ 1–2%, mạnh từ 2%, rất mạnh từ 10,5%")
    assert "chưa đủ dữ liệu" in gd.level_note(3.0, None, "Nhôm LME")


# ---- phase 18: base = last price change (max 14 days back) ----
def test_repeat_quote_keeps_measuring_from_the_last_change():
    # 12-02: 50 -> 12-04: 52 (change) -> 12-07: 52 again (repeat): mornings after 12-07 still measure from 12-04
    yard = [("2026-12-02", 50), ("2026-12-04", 52), ("2026-12-07", 52)]
    calls = history.mornings(main(yard), ROWS, "2026-12-12", [], None)
    c = calls["2026-12-11"]
    assert c["base_day"] == "2026-12-04" and c["base_kind"] == "change" and c["base_price"] == 52
    # world from the session before 12-04 (12-03 = 101) to 12-10 (100): −1% — not from 12-06 (104): −3,8%
    assert c["pct"] == pytest.approx(-1.0)
    assert calls["2026-12-03"]["base_kind"] == "first"


def test_logged_row_counts_only_with_the_same_base():
    yard = [("2026-12-02", 50), ("2026-12-04", 52), ("2026-12-07", 52)]
    old = log("2026-12-11", "2026-12-07", 9.0)                               # logged before phase 18 (no base_day)
    assert not history.mornings(main(yard), ROWS, "2026-12-12", [old], None)["2026-12-11"]["logged"]
    new = {**log("2026-12-11", "2026-12-07", -1.0), "base_day": "2026-12-04"}
    c = history.mornings(main(yard), ROWS, "2026-12-12", [new], None)["2026-12-11"]
    assert c["logged"] and c["pct"] == -1.0
    # before phase 18 and the base was the last quote anyway (it was the change): still "bot đã ghi"
    same = log("2026-12-06", "2026-12-04", 2.0)
    assert history.mornings(main(yard), ROWS, "2026-12-12", [same], None)["2026-12-06"]["logged"]
