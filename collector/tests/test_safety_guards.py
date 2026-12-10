"""Guards added after the phase-1 code review: bad input must fail loudly, not store wrong numbers."""
import json
from datetime import date
from pathlib import Path

import pytest
import requests

from scrapcast import http_client, vnd_conversion as conv, world_price_store as store
from scrapcast.models import Observation
from scrapcast.sources import shfe_daily, westmetall_lme

FIX = Path(__file__).parent / "fixtures"


# --- Westmetall -------------------------------------------------------------
def test_westmetall_swapped_columns_raise():
    raw = (FIX / "westmetall_lme_al.html").read_text(encoding="utf-8")
    swapped = raw.replace("Cash-Settlement", "TMP").replace("3-month", "Cash-Settlement").replace("TMP", "3-month")
    with pytest.raises(ValueError, match="unexpected columns"):
        westmetall_lme.parse(swapped, "AL")


def test_westmetall_without_header_raises():
    with pytest.raises(ValueError, match="no table header"):
        westmetall_lme.parse("<table><tr><td>09. December 2026</td><td>1</td><td>2</td><td>3</td></tr></table>", "AL")


def test_westmetall_dash_cell_is_skipped_not_zero():
    raw = ("<table><tr><th>date</th><th>LME Aluminium Cash-Settlement</th><th>LME Aluminium 3-month</th>"
           "<th>LME Aluminium stock</th></tr><tr><td>09. December 2026</td><td>-</td><td>2,811.00</td>"
           "<td>209,700</td></tr></table>")
    keys = {r.series_key: r.value for r in westmetall_lme.parse(raw, "AL")}
    assert "LME_AL_CASH" not in keys and keys["LME_AL_3M"] == 2811.0


# --- SHFE ---------------------------------------------------------------------
def test_shfe_file_for_another_day_raises():
    raw = (FIX / "shfe_kx20261209.json").read_text(encoding="utf-8")
    with pytest.raises(ValueError, match="file is for"):
        shfe_daily.parse(raw, date(2026, 12, 10))


def test_shfe_error_code_raises():
    data = json.loads((FIX / "shfe_kx20261209.json").read_text(encoding="utf-8"))
    data["o_code"] = "9999"
    with pytest.raises(ValueError, match="error code"):
        shfe_daily.parse(json.dumps(data), date(2026, 12, 9))


# --- store ----------------------------------------------------------------------
def test_mass_rewrite_of_old_values_is_refused(tmp_path):
    path = tmp_path / "p.csv"
    old = [Observation("A", f"2026-11-{d:02d}", 1.0, "USD/t", "t", "") for d in range(1, 11)]
    store.upsert(old, path)
    before = path.read_text()
    rewritten = [Observation(o.series_key, o.as_of_date, 2.0, "USD/t", "t", "") for o in old]
    with pytest.raises(store.SuspiciousRewrite):
        store.upsert(rewritten, path, protect_before="2026-12-01")
    assert path.read_text() == before                      # nothing written


def test_prev_value_change_counts_as_change(tmp_path):
    path = tmp_path / "p.csv"
    store.upsert([Observation("S", "2026-12-09", 1.0, "CNY/t", "t", "", "2701", 0.9)], path)
    assert store.upsert([Observation("S", "2026-12-09", 1.0, "CNY/t", "t", "", "2701", 0.95)], path) == (0, 1)


# --- FX age -------------------------------------------------------------------------
def test_fx_older_than_limit_is_missing():
    pts = [("2026-12-01", 26000.0)]
    assert conv.value_on_or_before(pts, "2026-12-08") == 26000.0     # 7 days: ok
    assert conv.value_on_or_before(pts, "2026-12-09") is None        # 8 days: too old


# --- HTTP retries ---------------------------------------------------------------------
class FakeResp:
    def __init__(self, code):
        self.status_code, self.text = code, "x"


def run_get(monkeypatch, codes):
    calls = []
    def fake_get(url, headers, timeout):
        calls.append(url)
        code = codes[min(len(calls) - 1, len(codes) - 1)]
        if code == "net":
            raise requests.ConnectionError("down")
        return FakeResp(code)
    monkeypatch.setattr(http_client.requests, "get", fake_get)
    monkeypatch.setattr(http_client.time, "sleep", lambda s: None)
    return calls


def test_429_is_not_retried(monkeypatch):
    calls = run_get(monkeypatch, [429])
    with pytest.raises(http_client.ClientError):
        http_client.get("http://x")
    assert len(calls) == 1


def test_5xx_and_network_errors_are_retried(monkeypatch):
    calls = run_get(monkeypatch, [503, "net", 200])
    assert http_client.get("http://x").status_code == 200 and len(calls) == 3


def test_zero_retries_means_one_request(monkeypatch):
    calls = run_get(monkeypatch, [503])
    with pytest.raises(RuntimeError):
        http_client.get("http://x", retries=0)
    assert len(calls) == 1
