"""Shanghai Futures Exchange daily settlement file kx{YYYYMMDD}.dat (JSON).

For each product we keep the MAIN contract (largest open interest) and also store the
previous settlement of that SAME contract, so a contract roll (e.g. 2701 -> 2702)
never looks like a price move. Non-trading days return HTTP 404.
"""
from __future__ import annotations

import json
from datetime import date

from scrapcast import http_client
from scrapcast.models import Observation

URL = "https://www.shfe.com.cn/data/tradedata/future/dailydata/kx{ymd}.dat"

# SHFE product id -> our series key. pb (lead) and ad (cast aluminium alloy) are stored for the background
# source test only (phase 23): not in config.ITEM_DRIVERS, so never shown on the page.
PRODUCTS = {"cu_f": "SHFE_CU", "al_f": "SHFE_AL", "rb_f": "SHFE_RB", "hc_f": "SHFE_HC",
            "pb_f": "SHFE_PB", "ad_f": "SHFE_AD"}
TEST_ONLY = frozenset({"SHFE_PB", "SHFE_AD"})   # nice to have: a day without them is still complete


def _num(value) -> float | None:
    try:
        return float(str(value).replace(",", ""))
    except (TypeError, ValueError):
        return None


def parse(raw: str, day: date, url: str = "") -> list[Observation]:
    data = json.loads(raw)
    # Never store another day's prices under the requested date.
    if str(data.get("o_code", "")) != "0000":
        raise ValueError(f"shfe: error code {data.get('o_code')!r} for {day}")
    if str(data.get("report_date", "")) != day.strftime("%Y%m%d"):
        raise ValueError(f"shfe: file is for {data.get('report_date')!r}, asked for {day}")
    rows = data.get("o_curinstrument", [])
    out: list[Observation] = []
    for product_id, series_key in PRODUCTS.items():
        contracts = [
            r for r in rows
            if str(r.get("PRODUCTID", "")).strip() == product_id
            and str(r.get("DELIVERYMONTH", "")).strip().isdigit()   # skip subtotal rows
            and _num(r.get("SETTLEMENTPRICE")) is not None
        ]
        if not contracts:
            continue
        main = max(contracts, key=lambda r: _num(r.get("OPENINTEREST")) or 0)
        out.append(Observation(
            series_key=series_key,
            as_of_date=day.isoformat(),
            value=_num(main["SETTLEMENTPRICE"]),
            unit="CNY/t",
            source="shfe",
            source_url=url,
            contract=str(main["DELIVERYMONTH"]).strip(),
            prev_value=_num(main.get("PRESETTLEMENTPRICE")),
        ))
    return out


def fetch(day: date) -> list[Observation]:
    """Raises http_client.NotFound on non-trading days."""
    url = URL.format(ymd=day.strftime("%Y%m%d"))
    return parse(http_client.get(url).text, day, url)
