from scrapcast import vnd_conversion as conv
from scrapcast import world_price_store as store
from scrapcast.models import FetchLogEntry, Observation


def obs(key, day, value, unit="USD/t", contract=""):
    return Observation(key, day, value, unit, "test", "http://x", contract=contract)


def test_upsert_adds_dedupes_and_records_corrections(tmp_path):
    path = tmp_path / "prices.csv"
    assert store.upsert([obs("A", "2026-12-01", 1.0), obs("A", "2026-12-02", 2.0)], path) == (2, 0)
    # identical re-fetch: no change, file untouched
    before = path.read_text()
    assert store.upsert([obs("A", "2026-12-01", 1.0)], path) == (0, 0)
    assert path.read_text() == before
    # source correction replaces the value
    assert store.upsert([obs("A", "2026-12-01", 1.5)], path) == (0, 1)
    rows = store.load_rows(path)
    assert rows[("A", "2026-12-01")]["value"] == "1.5"
    assert store.series(rows, "A") == [("2026-12-01", 1.5), ("2026-12-02", 2.0)]


def test_upsert_keeps_file_sorted(tmp_path):
    path = tmp_path / "prices.csv"
    store.upsert([obs("B", "2026-12-02", 1), obs("A", "2026-12-03", 1), obs("A", "2026-12-01", 1)], path)
    lines = path.read_text().splitlines()[1:]
    assert [l.split(",")[:2] for l in lines] == [["A", "2026-12-01"], ["A", "2026-12-03"], ["B", "2026-12-02"]]


def test_fetch_log_appends_with_header_once(tmp_path):
    path = tmp_path / "log.csv"
    store.append_log([FetchLogEntry("shfe", "NO_TRADING")], path)
    store.append_log([FetchLogEntry("fred", "FAILED", detail="timeout")], path)
    lines = path.read_text().splitlines()
    assert lines[0].startswith("run_at,source,status") and len(lines) == 3


def test_value_on_or_before_forward_fills_and_never_guesses():
    pts = [("2026-12-01", 26000.0), ("2026-12-03", 26100.0)]
    assert conv.value_on_or_before(pts, "2026-12-02") == 26000.0   # holiday -> previous day
    assert conv.value_on_or_before(pts, "2026-12-03") == 26100.0
    assert conv.value_on_or_before(pts, "2026-11-30") is None        # nothing earlier


def test_to_vnd_units():
    # LME copper 3M 12,265 USD/t at 26,160 VND/USD ~= 320.85k VND/kg (hand check 2026-12-10)
    v, unit = conv.to_vnd(12265, "USD/t", 26160, None)
    assert unit == "VND/kg" and round(v) == 320852
    v, _ = conv.to_vnd(20000, "CNY/t", None, 3955.3)
    assert round(v) == 79106
    v, _ = conv.to_vnd(5.5, "USD/lb", 26000, None)              # ~12,125 USD/t
    assert round(v) == round(5.5 * 2204.62262 * 26)
    v, unit = conv.to_vnd(100, "USD/bbl", 26000, None)
    assert unit == "VND/litre" and round(v) == round(100 * 26000 / 158.987)


def test_to_vnd_missing_fx_returns_none():
    assert conv.to_vnd(100, "USD/t", None, 3900)[0] is None
    assert conv.to_vnd(100, "CNY/t", 26000, None)[0] is None
