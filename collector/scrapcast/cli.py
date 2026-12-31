"""Command line entry point (run from collector/): python -m scrapcast.cli <command>

Commands: collect (world prices), report (data/evidence.md),
site [--record-signals] (data/site-data.json for the web app; the daily job also logs signals),
backfill --from YYYY-MM-DD (one-off: past LME years, FRED Brent, SHFE days + final Vietcombank rates).
"""
from __future__ import annotations

import argparse
import sys
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from scrapcast import (brent_fill, collector, config, evidence_markdown, evidence_report, shadow_report, signal_log,
                       site_data, web_data, yard_sheet_reader)
from scrapcast import world_price_store as store

REPORT_FILE = config.DATA_DIR / "evidence.md"


def _yard_prices(args: argparse.Namespace):
    if args.sheet_file:
        return yard_sheet_reader.parse(Path(args.sheet_file).read_text(encoding="utf-8-sig"))
    return yard_sheet_reader.fetch()


def cmd_site(args: argparse.Namespace) -> int:
    prices, problems = _yard_prices(args)                             # ONE Sheet download for everything
    series, rows = yard_sheet_reader.daily_series(prices), brent_fill.extend(store.load_rows())   # phase 21
    data = site_data.build(series, problems, rows, store.FETCH_LOG_FILE)
    if args.record_signals:
        # same data as the page, so the signal log always matches what the page showed
        n = signal_log.record(data["items"], data["today"])
        print(f"signals: {n} items recorded for {data['today']} -> {signal_log.SIGNALS_FILE}")
    others = yard_sheet_reader.other_series(prices)                    # other yards: comparison only (phase 15)
    web_path = web_data.write(web_data.build(series, problems, rows, store.FETCH_LOG_FILE, others=others))
    flagged = [i["item"] for i in data["items"] if i.get("since_last", {}).get("signal")]
    print(f"web data: {web_path} ({len(data['items'])} items, signal on: {', '.join(flagged) or 'none'})")
    return 0


def cmd_alert(args: argparse.Namespace) -> int:
    """Telegram message when a group's outlook changed (phase 17). Never fails the run: problems are printed."""
    import os

    from scrapcast import alert
    for msg in alert.run(web_data.WEB_DATA_FILE, os.environ.get("TELEGRAM_BOT_TOKEN"),
                         os.environ.get("TELEGRAM_CHAT_ID"), dry_run=args.dry_run):
        print(msg)
    return 0


def cmd_report(args: argparse.Namespace) -> int:
    prices, problems = _yard_prices(args)
    rows = brent_fill.extend(store.load_rows())
    evidence = evidence_report.build_all(yard_sheet_reader.daily_series(prices), rows)
    now_vn = datetime.now(ZoneInfo("Asia/Ho_Chi_Minh"))
    now = now_vn.strftime("%Y-%m-%d %H:%M (giờ VN)")
    shadow = shadow_report.build(evidence, rows, now_vn.date().isoformat())       # phase 23: background test
    REPORT_FILE.parent.mkdir(parents=True, exist_ok=True)
    REPORT_FILE.write_text(evidence_markdown.render(evidence, now, problems, shadow), encoding="utf-8")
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


def cmd_backfill(args: argparse.Namespace) -> int:
    first = date.fromisoformat(args.from_date)

    def show(r) -> None:
        print(f"{r.status:<10} {r.source:<24} rows={r.rows:<3} {r.detail}", flush=True)
    results = collector.backfill(first, on_result=show)
    if results and results[-1].source == "backfill":
        show(results[-1])
    stored = sum(r.status in ("OK", "PARTIAL") for r in results)
    bad = [r.source for r in results if r.status in ("FAILED", "PARTIAL")]
    print(f"done: {len(results)} requests, {stored} days stored, {len(bad)} failed or partial"
          + (f" ({', '.join(bad[:10])}{' ...' if len(bad) > 10 else ''})" if bad else "")
          + ". Run it again to retry; stored days are skipped.")
    return 1 if bad else 0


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
    p_alert = sub.add_parser("alert", help="Telegram message when a group's outlook changed (reads data/site-data.json)")
    p_alert.add_argument("--dry-run", action="store_true", help="print the message, send and log nothing")
    p_alert.set_defaults(func=cmd_alert)
    p_back = sub.add_parser("backfill", help="one-off: fill past LME years (Westmetall), FRED Brent, SHFE days, final Vietcombank rates and Yahoo Brent (BZ=F)")
    p_back.add_argument("--from", dest="from_date", required=True, help="first day, YYYY-MM-DD")
    p_back.set_defaults(func=cmd_backfill)
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
