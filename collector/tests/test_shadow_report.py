"""Phase 23: other world sources are scored in the background and never reach the page."""
import json
from datetime import date, datetime, timedelta, timezone

import pytest

from scrapcast import config, evidence_markdown, evidence_report, shadow_report, signal_log, web_data


def world(key, start, values, unit="USD/t"):
    """One value per calendar day; SHFE rows get prev_value = the day before (same contract)."""
    out, prev = {}, values[0]
    for i, v in enumerate(values):
        d = (date.fromisoformat(start) + timedelta(days=i)).isoformat()
        out[(key, d)] = {"value": str(v), "prev_value": str(prev), "contract": "2702", "unit": unit}
        prev = v
    return out


# yard drops 21 -> 20 on 01-08 and holds on 01-12; LME lead flat, SHFE lead -5% from 01-02
YARD = [("2026-12-28", 21.0), ("2027-01-08", 20.0), ("2027-01-12", 20.0)]
LME = world("LME_PB_3M", "2026-12-20", [2000.0] * 24)
SHFE = world("SHFE_PB", "2026-12-20", [100.0] * 13 + [95.0] * 11, "CNY/t")


def item(yard=YARD, rows=None, today="2027-01-12"):
    rows = {**LME, **SHFE} if rows is None else rows
    return shadow_report.build([evidence_report.build("Bình Honda", yard, rows)], rows, today)[0]


def test_known_answer_and_split_by_date():
    it = item()
    s = it.test[5]
    # quote 01-08, call of 01-03: LME 0% -> wrong, SHFE -5% -> right.
    # quote 01-12, call of 01-07 (price in force 21): yard 21 -> 20 counts as a drop too
    assert (s.n, s.right, s.hold, s.down) == (2, {"LME_PB_3M": 0, "SHFE_PB": 2}, 0, 2)
    assert it.before[5].n == 0 and (it.changes, it.new_changes) == (1, 1)
    # the same quotes one year earlier are "before", not test
    old = [(d.replace("2027", "2026").replace("2026-12", "2025-12"), p) for d, p in YARD]
    rows = {(k, d.replace("2027", "2026") if d > "2027" else d.replace("2026", "2025")): r
            for (k, d), r in {**LME, **SHFE}.items()}
    assert item(old, rows, "2026-01-12").test[5].n == 0 and item(old, rows, "2026-01-12").before[5].n == 2


def test_quote_without_a_call_from_one_source_is_left_out_for_all():
    rows = {**LME, **{k: r for k, r in SHFE.items() if k[1] >= "2027-01-05"}}      # SHFE starts after the base day
    assert item(rows=rows).test[5].n == 0


@pytest.mark.parametrize("right, hold, down, side, expected", [
    ({"LME_PB_3M": 4, "SHFE_PB": 9}, 3, 7, 5, True),
    ({"LME_PB_3M": 4, "SHFE_PB": 7}, 3, 7, 5, False),           # only ties with "luôn giảm"
    ({"LME_PB_3M": 4, "SHFE_PB": 9}, 3, 7, 3, False),           # worse than the current source at 3 and 7 days
])
def test_decision_rule(right, hold, down, side, expected):
    main = shadow_report.Score(12, right, hold, down)
    other = shadow_report.Score(12, {"LME_PB_3M": 4, "SHFE_PB": side}, 0, 0)
    it = shadow_report.ShadowItem("Bình Honda", "LME_PB_3M", ("SHFE_PB",), {}, {3: other, 5: main, 7: other, 10: other}, 15, 8)
    assert it.passes("SHFE_PB") is expected
    it.new_changes = 7
    assert it.passes("SHFE_PB") is None and it.missing == (0, 1)


def test_markdown_section():
    ev = evidence_report.build("Bình Honda", YARD, {**LME, **SHFE})
    text = evidence_markdown.render([ev], "2027-01-12", [], [item()])
    # 3 days: quote 01-12 is called on 01-09, when 20 is already in force -> the yard held, "quiet" is right
    assert "| Chì LME (đang dùng) | 1/2 | 0/2 | 0/2 | 0/2 |" in text and "| Chì SHFE | " in text
    assert "1/15 lần, trong đó 1/8 lần từ 01/01/2027 → chưa đủ dữ liệu để xét" in text
    assert text.count("Chưa có lần báo giá nào để chấm.") == 1                    # the "before" table is empty here
    assert "So sánh nguồn thử nghiệm" not in evidence_markdown.render([ev], "2027-01-12", [])


def test_every_shadow_source_is_collected_labelled_and_hidden_from_forecasts():
    from scrapcast.sources.shfe_daily import PRODUCTS, TEST_ONLY
    for name, sources in config.SHADOW_SOURCES.items():
        driver, crosses = config.ITEM_DRIVERS[name]
        for s in sources:
            assert s != driver and s in config.SERIES_LABELS and (s in PRODUCTS.values() or s in crosses)
    used = {k for d, c in config.ITEM_DRIVERS.values() for k in (d, *c)}
    assert set(PRODUCTS.values()) - used == TEST_ONLY


def test_page_data_and_signal_log_do_not_change(tmp_path, monkeypatch):
    now = datetime(2027, 1, 12, 3, 0, tzinfo=timezone.utc)

    def run(rows, name):
        data = web_data.build({"Bình Honda": YARD}, [], rows, tmp_path / "l.csv", now, tmp_path / "none.csv")
        signal_log.record(data["items"], data["today"], tmp_path / name)
        return json.dumps(data, sort_keys=True, default=str), (tmp_path / name).read_text()
    with_test = run({**LME, **SHFE}, "a.csv")
    monkeypatch.setattr(config, "SHADOW_SOURCES", {})
    assert run(LME, "b.csv") == with_test
