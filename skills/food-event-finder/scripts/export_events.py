#!/usr/bin/env python3
"""Export event Markdown records to CSV and JSON."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from eventlib import (
    CSV_FIELDS,
    EventLibError,
    csv_safe,
    dump_json,
    event_record_for_export,
    load_events,
    research_paths,
)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Export food-event Markdown files to CSV and JSON."
    )
    parser.add_argument(
        "--research-dir",
        required=True,
        help="Research directory containing events/",
    )
    parser.add_argument(
        "--skip-csv",
        action="store_true",
        help="Do not write the CSV export",
    )
    parser.add_argument(
        "--skip-json",
        action="store_true",
        help="Do not write the JSON export",
    )
    return parser.parse_args(argv)


def export_records(research_dir: Path) -> list[dict]:
    paths = research_paths(research_dir)
    events = load_events(paths["events"])
    records = []
    for event in events:
        markdown_file = f"events/{event['markdown_file']}"
        records.append(event_record_for_export(event, markdown_file))
    records.sort(
        key=lambda item: (
            item.get("start_date") or "9999-99-99",
            str(item.get("event_name") or ""),
            str(item.get("event_id") or ""),
        )
    )
    return records


def write_csv(path: Path, records: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=list(CSV_FIELDS),
            extrasaction="ignore",
            quoting=csv.QUOTE_MINIMAL,
        )
        writer.writeheader()
        for record in records:
            row = {field: csv_safe(record.get(field)) for field in CSV_FIELDS}
            writer.writerow(row)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    research_dir = Path(args.research_dir)
    paths = research_paths(research_dir)
    try:
        if not research_dir.exists():
            raise EventLibError(f"Research directory not found: {research_dir}")
        paths["events"].mkdir(parents=True, exist_ok=True)
        records = export_records(research_dir)
        if not args.skip_csv:
            write_csv(paths["csv"], records)
        if not args.skip_json:
            dump_json(paths["json"], records)
        print(
            json.dumps(
                {
                    "events": len(records),
                    "csv": None if args.skip_csv else str(paths["csv"]),
                    "json": None if args.skip_json else str(paths["json"]),
                }
            )
        )
        return 0
    except (OSError, EventLibError, csv.Error) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
