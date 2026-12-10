"""Command line entry point (run from collector/): python -m scrapcast.cli <command>

Commands: collect (world prices), report (data/evidence.md),
site [--record-signals] (data/site-data.json for the web app; the daily job also logs signals).
"""
from __future__ import annotations

import argparse
import sys
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from scrapcast import (collector, config, evidence_markdown, evidence_report, signal_log, site_data, web_data,
                       yard_sheet_reader)
from scrapcast import world_price_store as store

REPORT_FILE = config.DATA_DIR / "evidence.md"


def _yard_prices(args: argparse.Namespace):
    if args.sheet_file:
        return yard_sheet_reader.parse(Path(args.sheet_file).read_text(encoding="utf-8-sig"))
    return yard_sheet_reader.fetch()


def cmd_site(args: argparse.Namespace) -> int:
    prices, problems = _yard_prices(args)                             # ONE Sheet download for everything
    series, rows = yard_sheet_reader.daily_series(prices), store.load_rows()
    data = site_data.build(series, problems, rows, store.FETCH_LOG_FILE)
    if args.record_signals:
        # same data as the page, so the signal log always matches what the page showed
        n = signal_log.record(data["items"], data["today"])
        print(f"signals: {n} items recorded for {data['today']} -> {signal_log.SIGNALS_FILE}")
    web_path = web_data.write(web_data.build(series, problems, rows, store.FETCH_LOG_FILE))  # Next.js data
    flagged = [i["item"] for i in data["items"] if i.get("since_last", {}).get("signal")]
    print(f"web data: {web_path} ({len(data['items'])} items, signal on: {', '.join(flagged) or 'none'})")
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
    p_site = sub.add_parser("site", help="build data/site-data.json for the web app")
    p_site.add_argument("--sheet-file", help="read a saved CSV instead of downloading the Sheet")
    p_site.add_argument("--record-signals", action="store_true",
                        help="also log today's signals in data/signals.csv (daily data job only)")
    p_site.set_defaults(func=cmd_site)
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
