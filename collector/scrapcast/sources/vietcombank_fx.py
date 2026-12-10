"""Vietcombank exchange rates (XML). Only today's rates; the bank asks for at most
one request every 5 minutes, we make one per day. We store the SELL rate."""
from __future__ import annotations

import xml.etree.ElementTree as ET
from datetime import datetime

from scrapcast import http_client
from scrapcast.models import Observation

URL = "https://portal.vietcombank.com.vn/Usercontrols/TVPortal.TyGia/pXML.aspx"
CURRENCIES = {"USD": "USDVND_VCB_SELL", "CNY": "CNYVND_VCB_SELL"}


def parse(raw: str, url: str = URL) -> list[Observation]:
    root = ET.fromstring(raw.strip())
    stamp = (root.findtext("DateTime") or "").strip()      # e.g. 12/10/2026 3:34:20 PM
    day = datetime.strptime(stamp, "%m/%d/%Y %I:%M:%S %p").date().isoformat()
    out: list[Observation] = []
    for rate in root.findall("Exrate"):
        code = rate.get("CurrencyCode", "").strip()
        if code not in CURRENCIES:
            continue
        sell = rate.get("Sell", "").replace(",", "").strip()
        if not sell or sell == "-":
            continue
        out.append(Observation(CURRENCIES[code], day, float(sell), f"VND/{code}", "vietcombank", url))
    return out


def fetch() -> list[Observation]:
    # No retries: the bank allows one request per 5 minutes.
    return parse(http_client.get(URL, retries=0).text)
