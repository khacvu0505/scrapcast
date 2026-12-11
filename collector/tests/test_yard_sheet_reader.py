from pathlib import Path

import pytest

from scrapcast import yard_sheet_reader as reader

FIX = Path(__file__).parent / "fixtures"


def test_real_sheet_parses_comma_decimals_and_aliases():
    prices, problems = reader.parse((FIX / "yard_sheet_20261210.csv").read_text(encoding="utf-8"))
    assert problems == []
    assert len(prices) == 30
    series = reader.daily_series(prices)
    assert series["Nhớt"][0] == ("2026-10-30", 10.5)
    assert series["Nhôm"] == [("2026-11-19", 55.0), ("2026-11-27", 52.0), ("2026-11-30", 51.0), ("2026-12-05", 53.0)]
    assert ("2026-12-10", 8.1) in series["Sắt"]
    assert series["Xingfa + sàn cont"] == [("2026-11-25", 70.0), ("2026-12-10", 70.0)]  # Ngày áp dụng, not posting day


def test_aliases_and_spacing_map_to_one_item():
    raw = ("Ngày giờ tin,Ngày áp dụng,Mặt hàng,Giá\n"
           "2026-12-01 08:00,,bình nhỏ,22\n2026-12-02,,  Bình   Honda ,\"22,5\"\n2026-12-03,,HONDA,23\n")
    prices, _ = reader.parse(raw)
    assert {p.item for p in prices} == {"Bình Honda"}
    assert [p.day for p in prices] == ["2026-12-01", "2026-12-02", "2026-12-03"]   # falls back to Ngày giờ tin


def test_same_day_quotes_from_two_yards_use_median():
    raw = "Ngày áp dụng,Mặt hàng,Giá\n2026-12-01,Nhôm,52\n2026-12-01,Nhôm,55\n2026-12-01,Nhôm,53\n"
    prices, _ = reader.parse(raw)
    assert reader.daily_series(prices)["Nhôm"] == [("2026-12-01", 53.0)]


def test_bad_rows_are_reported_not_guessed():
    raw = "Ngày áp dụng,Mặt hàng,Giá\n2026-12-01,Nhôm,\n,Nhôm,52\n2026-12-02,,52\n2026-12-03,Nhôm,abc\n"
    prices, problems = reader.parse(raw)
    assert prices == [] and len(problems) == 4


def test_date_formats_and_invalid_dates():
    raw = ("Ngày áp dụng,Mặt hàng,Giá\n30/11/2026,Nhôm,51\n2026/12/05,Nhôm,53\n2026-11-27 05:49,Nhôm,52\n"
           "31/02/2026,Nhôm,50\nhôm qua,Nhôm,50\n")
    prices, problems = reader.parse(raw)
    assert reader.daily_series(prices)["Nhôm"] == [("2026-11-27", 52.0), ("2026-11-30", 51.0), ("2026-12-05", 53.0)]
    assert len(problems) == 2                                    # 31/02 and free text


def test_nfd_text_and_bom_header():
    import unicodedata
    nfd_item = unicodedata.normalize("NFD", "Nhôm")
    raw = "﻿Ngày giờ tin,Mặt hàng,Giá\n2026-12-01 08:00," + nfd_item + ",52\n"
    prices, problems = reader.parse(raw)
    assert problems == [] and prices[0].item == "Nhôm" and prices[0].day == "2026-12-01"


def test_price_bounds_reject_full_vnd_and_junk():
    raw = "Ngày áp dụng,Mặt hàng,Giá\n2026-12-01,Nhôm,70000\n2026-12-01,Nhôm,inf\n2026-12-01,Nhôm,0\n,,\n"
    prices, problems = reader.parse(raw)
    assert prices == [] and len(problems) == 3                   # blank row ignored silently


def test_future_dated_row_is_rejected():
    raw = "Ngày áp dụng,Mặt hàng,Giá\n2026-12-10,Nhôm,53\n2027-12-10,Nhôm,99\n"
    prices, problems = reader.parse(raw, today="2026-12-10")
    assert [p.day for p in prices] == ["2026-12-10"] and "future" in problems[0]


def test_unknown_item_is_kept_with_its_own_name():
    prices, _ = reader.parse("Ngày áp dụng,Mặt hàng,Giá\n2026-12-01,Inox 304,40\n")
    assert prices[0].item == "Inox 304"


def test_missing_columns_raise():
    with pytest.raises(ValueError, match="missing columns"):
        reader.parse("Ngày,Tên,Số\n2026-12-01,Nhôm,52\n")


def test_separate_yard_is_kept_out_of_our_series():
    # phase 15: Hoàng Huân is ~1 below our yard; mixed, 70 -> 68,5 would look like a −2,1% move
    raw = ("Ngày áp dụng,Nguồn (không bắt buộc),Mặt hàng,Giá\n"
           "2026-11-25,Nhôm Trường Thành,Xingfa + sàn cont,70\n"
           "2026-12-10,,Xingfa + sàn cont,70\n"
           "2026-12-10,Phế liệu Hoàng Huân,Xingfa + sàn cont,\"68,5\"\n"
           "2026-12-11,  phế LIỆU   hoàng huân ,bình nhỏ,21\n")
    prices, problems = reader.parse(raw)
    assert problems == [] and prices[2].source == "Phế liệu Hoàng Huân"
    assert reader.daily_series(prices)["Xingfa + sàn cont"] == [("2026-11-25", 70.0), ("2026-12-10", 70.0)]
    assert "Bình Honda" not in reader.daily_series(prices)
    assert reader.other_series(prices) == {"Hoàng Huân": {"Xingfa + sàn cont": [("2026-12-10", 68.5)],
                                                          "Bình Honda": [("2026-12-11", 21.0)]}}


def test_separate_label_matching():
    import unicodedata
    assert reader.separate_label(unicodedata.normalize("NFD", "Hoàng Huân")) == "Hoàng Huân"
    assert reader.separate_label("Phế Liệu Sài Gòn") is None and reader.separate_label("") is None


def test_nhom_may_is_nhom():
    # user 12-11: "nhôm máy" = nhôm (đồ) xe máy = the "Nhôm" line (53 on 05/12, still 53 on 11/12)
    raw = "Ngày áp dụng,Mặt hàng,Giá\n2026-12-05,Nhôm,53\n2026-12-11,Nhôm máy,53\n2026-12-12,nhôm xe máy,53\n"
    prices, _ = reader.parse(raw)
    assert {p.item for p in prices} == {"Nhôm"}
