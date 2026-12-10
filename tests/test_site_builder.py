import json
import re

import pytest

from scrapcast import site_builder


def embedded(html: str) -> dict:
    raw = re.search(r'<script id="data" type="application/json">(.*?)</script>', html, re.S).group(1)
    return json.loads(raw)


def test_data_is_inlined_and_round_trips():
    data = {"items": [{"item": "Nhôm", "last_price": 53.0}], "generated_at": "2026-12-10 16:00"}
    assert embedded(site_builder.render(data)) == data


def test_sheet_text_cannot_close_the_script_tag():
    evil = "</script><script>alert(1)</script><!--"
    html = site_builder.render({"items": [{"item": evil}]})
    template_tags = site_builder.TEMPLATE.read_text(encoding="utf-8").count("</script>")
    assert html.count("</script>") == template_tags          # nothing added by the data
    assert embedded(html)["items"][0]["item"] == evil        # value preserved after JSON parse


def test_chart_library_is_inlined_no_cdn():
    html = site_builder.render({"items": []})
    assert "cdn.jsdelivr" not in html and "Chart.js v4.4.1" in html
    assert "__SCRAPCAST_" not in html                         # every placeholder filled


def test_write_creates_index_html(tmp_path):
    path = site_builder.write({"items": []}, tmp_path)
    assert path.name == "index.html" and "ScrapCast" in path.read_text(encoding="utf-8")


def test_template_needs_each_placeholder_once(tmp_path):
    bad = tmp_path / "t.html"
    bad.write_text("__SCRAPCAST_DATA__ only", encoding="utf-8")
    with pytest.raises(ValueError, match="CHARTJS"):
        site_builder.render({}, template=bad)


def test_library_with_closing_script_tag_is_refused(tmp_path):
    lib = tmp_path / "lib.js"
    lib.write_text("var x = '</script>';", encoding="utf-8")
    with pytest.raises(ValueError, match="cannot be inlined"):
        site_builder.render({}, chartjs=lib)
