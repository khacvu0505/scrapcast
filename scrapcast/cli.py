"""Command line entry point: python -m scrapcast.cli <command>

Commands (phase 1): collect. Later phases add: report, alert, backfill.
"""
from __future__ import annotations

import argparse
import sys
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from scrapcast import collector, evidence_markdown, evidence_report, site_builder, site_data, yard_sheet_reader
from scrapcast import world_price_store as store

REPORT_FILE = Path(__file__).resolve().parent.parent / "reports" / "evidence.md"


def _yard_prices(args: argparse.Namespace):
    if args.sheet_file:
        return yard_sheet_reader.parse(Path(args.sheet_file).read_text(encoding="utf-8-sig"))
    return yard_sheet_reader.fetch()


def cmd_site(args: argparse.Namespace) -> int:
    prices, problems = _yard_prices(args)
    data = site_data.build(yard_sheet_reader.daily_series(prices), problems, store.load_rows(), store.FETCH_LOG_FILE)
    path = site_builder.write(data)
    flagged = [i["item"] for i in data["items"] if i.get("since_last", {}).get("signal")]
    print(f"site: {path} ({len(data['items'])} items, signal on: {', '.join(flagged) or 'none'})")
    return 0


def cmd_report(args: argparse.Namespace) -> int:
    prices, problems = _yard_prices(args)
    evidence = evidence_report.build_all(yard_sheet_reader.daily_series(prices), store.load_rows())
    now = datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).strftime("%Y-%m-%d %H:%M (giờ VN)")
    REPORT_FILE.parent.mkdir(parents=True, exist_ok=True)
    REPORT_FILE.write_text(evidence_markdown.render(evidence, now, problems), encoding="utf-8")
    print("\n".join(evidence_markdown.summary(evidence)))
    print(f"report: {REPORT_FILE} ({len(prices)} yard prices, {len(problems)} skipped rows)")
    return 0


def cmd_collect(args: argparse.Namespace) -> int:
    today = date.fromisoformat(args.date) if args.date else None
    results = collector.collect(today)
    for r in results:
        print(f"{r.status:<10} {r.source:<22} rows={r.rows:<5} {r.detail}")
    problems = [r for r in results if r.status in ("FAILED", "PARTIAL")]
    print(f"done: {len(results)} jobs, {len(problems)} failed or partial")
    # Exit 0 even with failures: one broken source must not stop the daily run.
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="scrapcast")
    sub = parser.add_subparsers(dest="command", required=True)
    p_collect = sub.add_parser("collect", help="fetch world prices and store them")
    p_collect.add_argument("--date", help="SHFE trading date to plan from, YYYY-MM-DD "
                           "(other sources always fetch live data)")
    p_collect.set_defaults(func=cmd_collect)
    p_report = sub.add_parser("report", help="compare yard prices (Google Sheet) with world prices")
    p_report.add_argument("--sheet-file", help="read a saved CSV instead of downloading the Sheet")
    p_report.set_defaults(func=cmd_report)
    p_site = sub.add_parser("site", help="build the dashboard page site/index.html")
    p_site.add_argument("--sheet-file", help="read a saved CSV instead of downloading the Sheet")
    p_site.set_defaults(func=cmd_site)
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
