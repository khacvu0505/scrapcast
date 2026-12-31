"""Telegram alert (phase 17): state per group, when to send, short text, never logs an unsent message."""
import json
from datetime import datetime

import pytest

from scrapcast import alert

TOKEN = "123456:SECRET-token"


def grp(name, bucket, dir_=0, pct=0.0, lag=None, expect=None, recheck=None, kind="change", day="2026-12-05",
        last_quote="2026-12-12", price=None, driver="LME_AL_3M"):
    return {"name": name, "lag": lag, "recheck": {"day": recheck, "when": "", "text": ""} if recheck else None,
            "main": name, "driver": driver, "items": [{"item": name, "last_price": price}] if price else [],
            "since": {"pct": pct, "kind": kind, "day": day, "last_quote": last_quote},
            "outlook": {"10": {"bucket": bucket, "dir": dir_, "expect_days": expect}}}


def site(groups, today="2026-12-14"):
    return {"today": today, "horizons": [1, 3, 5, 7, 10], "groups": groups}


NHOM_DOWN = grp("Nhôm các loại", "down", -1, -3.1, {"min": 10, "max": 13}, ["2026-12-21", "2026-12-24"], "2026-12-15",
                price=53)
QUIET = [grp("Đồng", "lean", -1, -1.3, recheck="2026-12-15"), grp("Bình ắc quy", "quiet", recheck="2026-12-19"),
         grp("Sắt", "quiet", recheck="2026-12-19"), grp("Nhớt", "unknown", pct=None, driver="BRENT_FRED")]


@pytest.mark.parametrize("bucket,dir_,state", [("up", 1, "up"), ("down", -1, "down"), ("watch", -1, "down"),
                                               ("watch", 1, "up"), ("lean", -1, "flat"), ("quiet", 0, "flat"),
                                               ("unknown", 0, None)])
def test_state_follows_the_panel_call(bucket, dir_, state):
    assert alert.group_state(grp("X", bucket, dir_), "10") == state


def test_first_run_sends_a_summary_with_one_line_per_call():
    msgs = alert.plan(site([NHOM_DOWN] + QUIET), [], weekday=0)
    assert [k for k, _ in msgs] == ["first"]
    assert msgs[0][1] == ("✅ ScrapCast đã bật — 14/12, các ngày tới\n\n"
                          "▼ Nhôm các loại (53): có thể GIẢM\n"
                          "   thế giới −3,1% từ 05/12 · vựa thường theo sau 10–13 ngày → khoảng 21–24/12\n"
                          "↘ Đồng: giảm nhẹ, chưa rõ — xem lại 15/12\n"
                          "→ Bình ắc quy, Sắt: chưa có tín hiệu — xem lại 19/12\n"
                          "? Nhớt: chờ giá dầu mới (EIA, giữa tuần)\n\nscrapcastcheck.vercel.app")


def rows(states, day="2026-12-13", kind="change"):
    return [{"date": day, "time": "06:30", "kind": kind, "group": g, "state": s} for g, s in states.items()]


SAME = {"Nhôm các loại": "flat", "Đồng": "flat", "Bình ắc quy": "flat", "Sắt": "flat", "Nhớt": ""}


def test_change_message_is_short_and_says_why_and_when():
    msgs = alert.plan(site([NHOM_DOWN] + QUIET), rows(SAME), weekday=1)
    assert msgs == [("change", "📢 ScrapCast 14/12 — có thay đổi\n\n▼ Nhôm các loại (53): có thể GIẢM\n"
                               "   thế giới −3,1% từ 05/12 · vựa thường theo sau 10–13 ngày → khoảng 21–24/12\n"
                               "Các loại khác: chưa đổi\n\nscrapcastcheck.vercel.app")]


def test_nothing_changed_no_message_and_unknown_is_never_a_change():
    flat = [grp("Nhôm các loại", "quiet")] + QUIET
    assert alert.plan(site(flat), rows(SAME), weekday=2) == []
    # Nhớt was "chưa có tín hiệu" once, now "?": still no message (last known state kept)
    assert alert.plan(site(flat), rows({**SAME, "Nhớt": "flat"}), weekday=2) == []


def test_back_to_flat_says_the_yard_changed_or_the_world_turned():
    last = rows({**SAME, "Nhôm các loại": "down"})
    yard = grp("Nhôm các loại", "quiet", pct=0.0, day="2026-12-17", last_quote="2026-12-17", price=52, recheck="2026-12-22")
    text = alert.plan(site([yard] + QUIET, "2026-12-18"), last, weekday=4)[0][1]
    assert "→ Nhôm các loại (52): HẾT TÍN HIỆU tăng/giảm — xem lại 22/12\n   vựa đã đổi giá 17/12\n" in text
    world = grp("Nhôm các loại", "lean", -1, -0.8)
    assert "   thế giới giờ chỉ còn −0,8%\n" in alert.plan(site([world] + QUIET), last, weekday=4)[0][1]


def test_monday_summary_once_a_day_even_without_change():
    flat = [grp("Nhôm các loại", "quiet")] + QUIET
    msgs = alert.plan(site(flat), rows(SAME), weekday=0)
    assert [k for k, _ in msgs] == ["weekly"] and msgs[0][1].startswith("📋 ScrapCast 14/12 — các ngày tới\n\n→ ")
    assert alert.plan(site(flat), rows(SAME) + rows(SAME, "2026-12-14", "weekly"), weekday=0) == []


def test_span_across_months_and_one_day():
    assert alert._span(["2026-12-28", "2027-01-02"]) == "28/12–02/01"
    assert alert._span(["2026-12-21", "2026-12-21"]) == "21/12"


def _run(tmp_path, sender, token=TOKEN, chat="42", dry=False):
    p = tmp_path / "site.json"
    p.write_text(json.dumps(site([NHOM_DOWN] + QUIET)), encoding="utf-8")
    log = tmp_path / "alerts.csv"
    out = alert.run(p, token, chat, dry, log, datetime(2026, 12, 14, 6, 31, tzinfo=alert.VN_TZ), sender)
    return out, alert.load(log)


def test_sent_message_logs_every_group_state(tmp_path):
    sent = []
    out, logged = _run(tmp_path, lambda text, t, c: sent.append((text, c)))
    assert out == ["alert: đã gửi first"] and sent[0][1] == "42"
    assert [(r["group"], r["state"]) for r in logged] == [("Nhôm các loại", "down"), ("Đồng", "flat"),
                                                          ("Bình ắc quy", "flat"), ("Sắt", "flat"), ("Nhớt", "")]


def test_missing_secrets_dry_run_and_errors_log_nothing(tmp_path):
    never = lambda *a: pytest.fail("must not send")
    assert "chưa cài" in _run(tmp_path, never, token=None)[0][0] and _run(tmp_path, never, token=None)[1] == []
    out, logged = _run(tmp_path, never, dry=True)
    assert out[0].startswith("alert (dry-run, first):") and logged == []
    out, logged = _run(tmp_path, lambda *a: "Telegram HTTP 401 Unauthorized")
    assert "lỗi" in out[0] and logged == []


def test_send_error_text_never_contains_the_token(monkeypatch):
    class Resp:
        status_code = 400
        def json(self):
            return {"ok": False, "description": f"bad request for bot{TOKEN}"}
    monkeypatch.setattr(alert.requests, "post", lambda *a, **k: Resp())
    err = alert.send("hi", TOKEN, "42")
    assert err and TOKEN not in err and "<token>" in err
