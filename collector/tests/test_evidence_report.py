"""Evidence logic on synthetic data with known answers."""
import pytest

from scrapcast import evidence_markdown, evidence_report


def world_rows(values: dict[str, float], key="LME_AL_3M", unit="USD/t"):
    return {(key, d): {"value": str(v), "prev_value": "", "contract": "", "unit": unit} for d, v in values.items()}


def daily(start: int, end: int, fn) -> dict[str, float]:
    return {f"2026-12-{d:02d}": fn(d) for d in range(start, end + 1)}


def test_known_answer_world_drop_then_yard_drop_seven_days_later():
    rows = world_rows(daily(1, 20, lambda d: 100.0 if d < 10 else 95.0))   # world -5% on 12-10
    prices = [("2026-12-05", 50.0), ("2026-12-17", 47.5), ("2026-12-20", 47.5)]
    ev = evidence_report.build("Nhôm", prices, rows)
    drop, flat = ev.intervals
    assert drop.actual == -1 and drop.world.pct == pytest.approx(-5.0)
    assert drop.match is True and drop.lag_days == 7               # crossed -2% on 12-10, yard moved 12-17
    assert drop.predicted == -1
    assert flat.actual == 0 and flat.predicted == 0 and flat.match is None
    assert ev.score("match") == (1, 1)
    assert ev.score("rule") == (2, 2)
    assert ev.score("baseline") == (1, 2)


def test_window_catches_world_move_before_previous_quote():
    # world drops -5% on 12-19; yard quotes 12-20 (not yet reacted) then drops on 12-23
    rows = world_rows(daily(1, 31, lambda d: 100.0 if d < 19 else 95.0))
    ev = evidence_report.build("Nhôm", [("2026-12-20", 55.0), ("2026-12-23", 52.0)], rows)
    iv = ev.intervals[0]
    assert iv.world.pct == pytest.approx(0.0) and iv.match is False      # since-previous-quote view misses it
    assert iv.window.pct == pytest.approx(-5.0) and iv.window_match is True
    assert iv.lag_days == 4                                              # crossed on 12-19, yard moved 12-23
    assert ev.score("window_match") == (1, 1)


def test_match_by_source_compares_driver_and_cross_check():
    rows = world_rows(daily(1, 20, lambda d: 100.0))                                    # LME flat
    rows.update(world_rows(daily(1, 20, lambda d: 50.0 if d < 10 else 47.0), key="COMEX_ALI"))  # COMEX -6%
    ev = evidence_report.build("Nhôm", [("2026-12-05", 50.0), ("2026-12-17", 47.5)], rows)
    by_source = ev.match_by_source()
    assert by_source["LME_AL_3M"] == (0, 1) and by_source["COMEX_ALI"] == (1, 1)
    assert by_source["SHFE_AL"] == (0, 0)                                               # no data -> unmeasured


def test_yard_moves_against_world_is_a_mismatch():
    rows = world_rows(daily(1, 20, lambda d: 100.0 if d < 10 else 104.0))  # world +4%
    ev = evidence_report.build("Nhôm", [("2026-12-05", 50.0), ("2026-12-15", 48.0)], rows)
    assert ev.intervals[0].match is False and ev.intervals[0].lag_days is None


def test_no_lag_on_mismatch_even_if_world_briefly_crossed_yard_direction():
    # world dips -3% on 12-06, then rallies to +5%: net up, yard goes down -> mismatch, no lag
    rows = world_rows(daily(1, 20, lambda d: 100.0 if d < 6 else (97.0 if d < 9 else 105.0)))
    ev = evidence_report.build("Nhôm", [("2026-12-05", 50.0), ("2026-12-15", 48.0)], rows)
    assert ev.intervals[0].match is False and ev.intervals[0].lag_days is None


def test_missing_world_data_is_unknown_not_a_mismatch():
    ev = evidence_report.build("Nhôm", [("2026-12-05", 50.0), ("2026-12-15", 48.0)], {})
    iv = ev.intervals[0]
    assert iv.world.pct is None and iv.match is None and iv.predicted is None
    assert ev.score("match") == (0, 0) and ev.score("rule") == (0, 0)


def test_small_yard_change_is_noise():
    rows = world_rows(daily(1, 20, lambda d: 100.0))
    ev = evidence_report.build("Nhôm", [("2026-12-05", 52.0), ("2026-12-15", 52.2)], rows)   # +0.38%
    assert ev.intervals[0].actual == 0 and ev.events == []


def test_ratio_needs_fx_and_uses_vnd():
    rows = world_rows(daily(1, 10, lambda d: 2000.0))                     # 2000 USD/t
    rows[("USDVND_VCB_SELL", "2026-12-01")] = {"value": "25000"}
    ev = evidence_report.build("Nhôm", [("2026-12-05", 45.0)], rows)      # 45k VND/kg vs 50k VND/kg
    assert ev.ratios == [("2026-12-05", pytest.approx(0.9))]


def test_unknown_item_has_no_driver_and_markdown_says_so():
    ev = evidence_report.build("Inox 304", [("2026-12-05", 40.0)], {})
    assert ev.driver is None
    text = evidence_markdown.render([ev], "2026-12-10", [])
    assert "Chưa gắn giá thế giới" in text


def test_markdown_shows_counts_and_progress():
    rows = world_rows(daily(1, 20, lambda d: 100.0 if d < 10 else 95.0))
    ev = evidence_report.build("Nhôm", [("2026-12-05", 50.0), ("2026-12-17", 47.5)], rows)
    text = evidence_markdown.render([ev], "2026-12-10", ["row 9: skipped"])
    assert "1/25 lần đổi giá (chưa đủ dữ liệu)" in text
    assert "1/1 (100%)" in text and "row 9: skipped" in text
    assert evidence_markdown.summary([ev]) == ["Nhôm: 1/15 lần đổi giá, khớp chiều 1/1"]
