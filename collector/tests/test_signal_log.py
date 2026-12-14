from scrapcast import signal_log as sl


def item(name, pct, signal, price=50.0, last_day="2026-12-01", driver="LME_AL_3M"):
    return {"item": name, "driver": driver, "last_price": price, "last_day": last_day,
            "since_last": {"pct": pct, "signal": signal}}


def test_record_first_run_of_the_day_wins_and_skips_items_without_driver(tmp_path):
    path = tmp_path / "signals.csv"
    assert sl.record([item("Nhôm", -2.5, -1), item("Inox", 1.0, 0, driver=None)], "2026-12-10", path) == 1
    # afternoon re-run (yard already quoted): the morning row stays, only a new item is added
    assert sl.record([item("Nhôm", 0.0, 0), item("Sắt", 0.4, 0)], "2026-12-10", path) == 1
    sl.record([item("Nhôm", -1.0, 0)], "2026-12-11", path)
    rows = sl.load(path)
    assert [(r["date"], r["item"], r["world_pct"]) for r in rows] == [
        ("2026-12-10", "Nhôm", "-2.5"), ("2026-12-10", "Sắt", "0.4"), ("2026-12-11", "Nhôm", "-1.0")]


def test_unknown_world_move_is_logged_empty_not_zero(tmp_path):
    path = tmp_path / "signals.csv"
    sl.record([item("Nhôm", None, 0)], "2026-12-10", path)
    assert sl.load(path)[0]["world_pct"] == ""


def row(day, signal, price=50.0, base_day="2026-12-01", world="-2.5"):
    return {"date": day, "item": "Nhôm", "signal": str(signal), "yard_price": str(price),
            "last_yard_day": base_day, "world_pct": world}


def test_outcome_correct_wrong_no_quote_and_not_yet_due():
    yard = [("2026-12-01", 50.0), ("2026-12-04", 48.0)]                  # yard cut 4% on 12-04
    assert sl.outcome(row("2026-12-02", -1), yard, 3, "2026-12-10")["correct"] is True
    assert sl.outcome(row("2026-12-02", +1), yard, 3, "2026-12-10")["correct"] is False
    assert sl.outcome(row("2026-12-05", -1, 48.0, "2026-12-04"), yard, 3, "2026-12-10") == {"h": 3, "status": "no_quote"}
    assert sl.outcome(row("2026-12-09", -1), yard, 3, "2026-12-10") is None   # 12-12 not reached


def test_quote_on_the_signal_day_counts():
    # the daily run is at 06:30; the yard quoted later that same day
    yard = [("2026-12-01", 50.0), ("2026-12-03", 48.0)]
    assert sl.outcome(row("2026-12-03", -1), yard, 3, "2026-12-10")["correct"] is True


def test_corrected_or_late_entered_base_is_excluded():
    corrected = [("2026-12-01", 53.0), ("2026-12-06", 52.0)]             # logged base was 50, Sheet now says 53
    assert sl.outcome(row("2026-12-02", -1), corrected, 5, "2026-12-20")["status"] == "base_changed"
    late = [("2026-12-01", 50.0), ("2026-12-04", 48.0), ("2026-12-08", 48.0)]  # 12-04 typed in after the 12-05 row
    assert sl.outcome(row("2026-12-05", -1), late, 5, "2026-12-20")["status"] == "base_changed"


def test_unknown_world_move_is_not_scored():
    yard = [("2026-12-01", 50.0), ("2026-12-03", 50.0)]
    assert sl.outcome(row("2026-12-02", 0, world=""), yard, 3, "2026-12-10")["status"] == "unknown"


def test_small_yard_change_counts_as_no_change_for_baseline():
    yard = [("2026-12-01", 50.0), ("2026-12-03", 50.2)]                  # +0.4% < noise floor
    o = sl.outcome(row("2026-12-02", 0), yard, 5, "2026-12-10")
    assert o["actual"] == 0 and o["correct"] is True and o["baseline_correct"] is True


def test_repeated_days_of_one_situation_count_once():
    # page shows "-1" every day for 9 days while waiting for one yard cut: ONE episode, not 9 hits
    yard = {"Nhôm": [("2026-12-01", 50.0), ("2026-12-10", 47.0)]}
    rows = [row(f"2026-12-{d:02d}", -1) for d in range(2, 11)]
    s = sl.score(rows, yard, "2026-12-31")["Nhôm"]
    assert s[10]["signals"] == 1 and s[10]["signal_hits"] == 1


def test_signal_compared_with_baseline_on_the_same_episodes():
    yard = {"Nhôm": [("2026-12-01", 50.0), ("2026-12-06", 48.0), ("2026-12-20", 48.0)]}
    rows = [row("2026-12-02", -1),                                         # episode 1: signal, yard cut -> hit
            row("2026-12-07", 0, 48.0, "2026-12-06")]                      # episode 2: no signal, yard flat
    s = sl.score(rows, yard, "2026-12-31")["Nhôm"][5]
    assert (s["signals"], s["signal_hits"], s["signal_baseline"]) == (1, 1, 0)
    assert (s["n"], s["correct"], s["baseline"]) == (1, 1, 0)             # 12-07 has no new quote within 5 days
    assert s["no_quote"] == 1


def test_record_writes_the_base_day(tmp_path):
    # phase 18: the row says what the world move was measured from (old rows: empty)
    path = tmp_path / "signals.csv"
    it = item("Nhôm", -3.1, -1, price=53.0, last_day="2026-12-12")
    it["since_last"]["base_day"] = "2026-12-05"
    sl.record([it], "2026-12-13", path)
    r = sl.load(path)[0]
    assert r["last_yard_day"] == "2026-12-12" and r["base_day"] == "2026-12-05"
