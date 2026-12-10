"""Write the dashboard page: one self-contained site/index.html.

Data and the chart library are inlined, so the page needs no CDN (a slow CDN can never
blank it), works offline and opens straight from disk.
"""
from __future__ import annotations

import json
from pathlib import Path

TEMPLATE = Path(__file__).with_name("site_template.html")
CHARTJS = Path(__file__).parent / "static" / "chart-4.4.1.umd.js"   # MIT License
SITE_DIR = Path(__file__).resolve().parent.parent / "site"
DATA_PLACEHOLDER = "__SCRAPCAST_DATA__"
CHARTJS_PLACEHOLDER = "__SCRAPCAST_CHARTJS__"


def _safe_json(data: dict) -> str:
    # Sheet text is user input: inside <script>, "</script>" or "<!--" would break the page.
    # <-style escapes are valid JSON and can never close the tag.
    payload = json.dumps(data, ensure_ascii=False)
    return payload.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")


def render(data: dict, template: Path | None = None, chartjs: Path | None = None) -> str:
    html = (template or TEMPLATE).read_text(encoding="utf-8")
    lib = (chartjs or CHARTJS).read_text(encoding="utf-8")
    for ph in (DATA_PLACEHOLDER, CHARTJS_PLACEHOLDER):
        if html.count(ph) != 1:
            raise ValueError(f"site template must contain {ph} exactly once")
    if "</script" in lib.lower():
        raise ValueError("chart library contains '</script' and cannot be inlined")
    # Insert the library first: the data must never be scanned for the library placeholder.
    return html.replace(CHARTJS_PLACEHOLDER, lib).replace(DATA_PLACEHOLDER, _safe_json(data), 1)


def write(data: dict, out_dir: Path = SITE_DIR) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / "index.html"
    tmp = path.with_suffix(".tmp")
    tmp.write_text(render(data), encoding="utf-8")
    tmp.replace(path)
    return path
