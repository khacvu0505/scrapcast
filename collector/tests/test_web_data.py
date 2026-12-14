import json
from datetime import datetime, timezone

from scrapcast import web_data

NOW = datetime(2026, 12, 20, 3, 0, tzinfo=timezone.utc)


def world_rows(values, key="LME_AL_3M", unit="USD/t", contract="", prev=None):
    return {(key, d): {"value": str(v), "prev_value": "" if prev is None else str(prev(d, v)),
                       "contract": contract, "unit": unit} for d, v in values.items()}


def dec(start, end, fn):
    return {f"2026-12-{d:02d}": fn(d) for d in range(start, end + 1)}


def test_slugify_vietnamese_names():
    assert web_data.slugify("Đồng mô tơ") == "dong-mo-to"
    assert web_data.slugify("Xingfa + sàn cont") == "xingfa-san-cont"
    assert web_data.slugify("Đà trắng (6063)") == "da-trang-6063"
    assert web_data.slugify("!!!") == "item"


def test_contract_items_share_world_series_and_keep_evidence(tmp_path):
    rows = world_rows(dec(1, 19, lambda d: 100.0 if d < 12 else 95.0))
    series = {"Nhôm": [("2026-12-05", 55.0), ("2026-12-15", 52.0)], "Máy xô": [("2026-12-10", 50.0)]}
    data = web_data.build(series, ["row 3: skipped"], rows, tmp_path / "log.csv", NOW, tmp_path / "s.csv")
    assert data["schema_version"] == 4 and data["skipped_count"] == 1
    assert list(data["world_series"]) == ["LME_AL_3M"]                          # stored once, shared
    s = data["world_series"]["LME_AL_3M"]
    assert s["label"] == "Nhôm LME" and s["unit"] == "USD/t" and s["points"][0] == ["2026-12-01", 100.0]
    nhom = next(i for i in data["items"] if i["item"] == "Nhôm")
    assert nhom["slug"] == "nhom" and nhom["yard"] == [["2026-12-05", 55.0], ["2026-12-15", 52.0]]
    assert "chart" not in nhom and nhom["crosses"] == ["SHFE_AL", "COMEX_ALI"]
    iv = nhom["intervals"][0]
    assert iv["change_pct"] == -5.45 and iv["world_pct"] == -5.0 and iv["match"] is True
    # groups (phase 09): only groups with quoted items; aluminium follows Nhôm (2 quotes vs 1)
    assert [g["key"] for g in data["groups"]] == ["al"]
    al = data["groups"][0]
    assert al["main"] == "Nhôm" and [i["item"] for i in al["items"]] == ["Nhôm", "Máy xô"]
    assert set(al["outlook"]) == {"1", "3", "5", "7", "10"} and set(al["periods"]) == {"3", "7", "14", "30", "91", "ytd", "365"}
    assert al["bands"][0]["kind"] == "same" and data["lean_pct"] == 1.0


def test_shfe_history_is_chained_across_roll(tmp_path):
    # 12-02 is a contract roll: raw settlement +3%, but the same-contract return is 0%
    rows = {("SHFE_RB", "2026-12-01"): {"value": "3000", "prev_value": "3000", "contract": "2705", "unit": "CNY/t"},
            ("SHFE_RB", "2026-12-02"): {"value": "3090", "prev_value": "3090", "contract": "2710", "unit": "CNY/t"}}
    data = web_data.build({"Sắt": [("2026-12-10", 8.1)]}, [], rows, tmp_path / "l.csv", NOW, tmp_path / "s.csv")
    s = data["world_series"]["SHFE_RB"]
    assert s["chained"] is True and [v for _, v in s["points"]] == [3090.0, 3090.0]   # no fake jump; last = real


def test_world_history_reaches_back_before_first_yard_price(tmp_path):
    old = {"2025-05-01": 99.0, "2025-05-20": 100.0, "2025-12-01": 101.0}
    rows = world_rows(old)
    data = web_data.build({"Nhôm": [("2025-06-01", 50.0)]}, [], rows, tmp_path / "l.csv", NOW, tmp_path / "s.csv")   # NOW = 2026-12-20
    days = [d for d, _ in data["world_series"]["LME_AL_3M"]["points"]]
    # kept from 2 weeks before the first yard price (2025-05-18); a 400-day cut-off alone would start 2025-11-15
    assert days == ["2025-05-20", "2025-12-01"]


def test_market_moves_and_logged_signals_with_outcomes(tmp_path):
    from scrapcast import signal_log
    rows = world_rows(dec(1, 19, lambda d: 100.0 + d))                         # 101 .. 119
    sig = tmp_path / "s.csv"
    signal_log.record([{"item": "Nhôm", "driver": "LME_AL_3M", "last_price": 50.0, "last_day": "2026-12-01",
                        "since_last": {"pct": -2.5, "signal": -1}}], "2026-12-02", sig)
    series = {"Nhôm": [("2026-12-01", 50.0), ("2026-12-04", 48.0)]}        # yard cut 2 days after the signal
    data = web_data.build(series, [], rows, tmp_path / "l.csv", NOW, sig)
    m = data["market"][0]
    assert m["key"] == "LME_AL_3M" and m["value"] == 119.0 and m["moves"]["3"] == round((119 / 116 - 1) * 100, 2)
    assert data["horizons"] == [1, 3, 5, 7, 10]
    # phase 19: the last 10 sessions, oldest first, each vs the session before
    assert [d["day"] for d in m["daily"]] == [f"2026-12-{d:02d}" for d in range(10, 20)]
    assert m["daily"][0]["pct"] == round((110 / 109 - 1) * 100, 2) and m["daily"][-1]["pct"] == round((119 / 118 - 1) * 100, 2)
    nhom = data["items"][0]
    assert nhom["signals"][0]["outcomes"]["3"]["correct"] is True
    assert nhom["horizon_scores"]["3"]["signal_hits"] == 1


def test_market_shfe_gap_is_unknown_not_a_wrong_number(tmp_path):
    def shfe(day, value, prev, contract="2701"):
        return {"value": str(value), "prev_value": str(prev), "contract": contract, "unit": "CNY/t"}
    # 12-03 is missing: the chain 12-02 -> 12-04 cannot be verified
    rows = {("SHFE_AL", "2026-12-01"): shfe("2026-12-01", 100, 100), ("SHFE_AL", "2026-12-02"): shfe("2026-12-02", 101, 100),
            ("SHFE_AL", "2026-12-04"): shfe("2026-12-04", 105, 103), ("SHFE_AL", "2026-12-07"): shfe("2026-12-07", 106, 105)}
    data = web_data.build({"Nhôm": [("2026-12-05", 50.0)]}, [], rows, tmp_path / "l.csv", NOW, tmp_path / "s.csv")
    m = next(r for r in data["market"] if r["key"] == "SHFE_AL")
    assert m["moves"]["3"] is None                                           # spans the gap: unknown, not +x%
    # daily: the session after the gap is unknown; the others are real (SHFE chained within the contract)
    assert [(d["day"], d["pct"]) for d in m["daily"]] == [("2026-12-02", 1.0), ("2026-12-04", None),
                                                          ("2026-12-07", round((106 / 105 - 1) * 100, 2))]


def test_written_json_round_trips(tmp_path):
    path = web_data.write({"schema_version": 1, "items": [{"item": "Nhôm"}]}, tmp_path / "site-data.json")
    assert json.loads(path.read_text(encoding="utf-8"))["items"][0]["item"] == "Nhôm"


def test_other_yards_are_shown_against_their_own_previous_quote():
    others = {"Hoàng Huân": {"Bình Honda": [("2026-12-08", 20.5), ("2026-12-10", 21.0)]}}
    out = web_data._others("Bình Honda", others)
    assert out == [{"source": "Hoàng Huân", "last_day": "2026-12-10", "last_price": 21.0, "prev_day": "2026-12-08",
                    "prev_price": 20.5, "change_pct": 2.44, "yard": [["2026-12-08", 20.5], ["2026-12-10", 21.0]]}]
    assert web_data._others("Nhôm", others) == [] and web_data._others("Nhôm", None) == []
    one = web_data._others("Bình Honda", {"Hoàng Huân": {"Bình Honda": [("2026-12-10", 21.0)]}})[0]
    assert one["prev_price"] is None and one["change_pct"] is None


def test_market_row_says_which_group_uses_the_series():
    # sources page: "Dùng cho" column (main driver vs cross-check only), from config — nothing hard-coded on the web
    assert web_data.used_for("LME_AL_3M") == {"main": ["Nhôm các loại"], "check": []}
    assert web_data.used_for("COMEX_HG") == {"main": [], "check": ["Đồng"]}
    assert web_data.used_for("SHFE_HC") == {"main": [], "check": ["Sắt"]}
    assert web_data.used_for("BRENT_YAHOO") == {"main": [], "check": []}
