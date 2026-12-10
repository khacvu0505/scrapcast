"""CSV storage for world prices (data/world_prices.csv) and the fetch log.

One row per (series_key, as_of_date). Re-fetching the same day replaces the row only
if the value changed (a source correction); identical re-fetches are no-ops, so the
file and its git history stay clean.
"""
from __future__ import annotations

import csv
from pathlib import Path

from scrapcast.models import FETCH_LOG_FIELDS, OBSERVATION_FIELDS, FetchLogEntry, Observation

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
PRICES_FILE = DATA_DIR / "world_prices.csv"
FETCH_LOG_FILE = DATA_DIR / "fetch_log.csv"


def load_rows(path: Path = PRICES_FILE) -> dict[tuple[str, str], dict]:
    if not path.exists():
        return {}
    with path.open(encoding="utf-8", newline="") as fh:
        return {(r["series_key"], r["as_of_date"]): r for r in csv.DictReader(fh)}


MAX_OLD_CHANGES = 3   # more corrections than this to old dates in one run = suspicious


class SuspiciousRewrite(Exception):
    """A single fetch tried to rewrite many old values (e.g. a source swapped columns)."""


def _same(a: str, b: str) -> bool:
    try:
        return abs(float(a) - float(b)) < 1e-9
    except (TypeError, ValueError):
        return str(a) == str(b)


def _unchanged(old: dict, new: dict) -> bool:
    return (_same(old["value"], new["value"]) and _same(old.get("prev_value", ""), new["prev_value"])
            and old.get("contract", "") == new["contract"] and old.get("unit", "") == new["unit"])


def upsert(observations: list[Observation], path: Path = PRICES_FILE,
           protect_before: str | None = None) -> tuple[int, int]:
    """Merge observations into the CSV. Returns (added, changed).

    protect_before (YYYY-MM-DD): if more than MAX_OLD_CHANGES rows dated before it would
    change, raise SuspiciousRewrite and write nothing — old history is never silently replaced.
    """
    rows = load_rows(path)
    added = changed = old_changes = 0
    for obs in observations:
        key = (obs.series_key, obs.as_of_date)
        new_row = {k: str(v) for k, v in obs.to_row().items()}
        old = rows.get(key)
        if old is None:
            added += 1
        elif _unchanged(old, new_row):
            continue  # nothing new; keep the original fetched_at
        else:
            changed += 1
            if protect_before and obs.as_of_date < protect_before:
                old_changes += 1
        rows[key] = new_row
    if old_changes > MAX_OLD_CHANGES:
        raise SuspiciousRewrite(f"{old_changes} values before {protect_before} would change; nothing written")
    if added or changed:
        _write(rows, path)
    return added, changed


def _write(rows: dict[tuple[str, str], dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    with tmp.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=OBSERVATION_FIELDS)
        writer.writeheader()
        for key in sorted(rows):
            writer.writerow({f: rows[key].get(f, "") for f in OBSERVATION_FIELDS})
    tmp.replace(path)  # atomic: a crash never leaves a half-written file


def append_log(entries: list[FetchLogEntry], path: Path = FETCH_LOG_FILE) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    new_file = not path.exists()
    with path.open("a", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=FETCH_LOG_FIELDS)
        if new_file:
            writer.writeheader()
        for e in entries:
            writer.writerow(e.to_row())


def series(rows: dict[tuple[str, str], dict], series_key: str) -> list[tuple[str, float]]:
    """Sorted (date, value) pairs for one series."""
    return sorted((d, float(r["value"])) for (k, d), r in rows.items() if k == series_key)
