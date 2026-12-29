#!/usr/bin/env python3
"""Deduplicate discovered food-event records and preserve stable identifiers."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from eventlib import (
    EventLibError,
    dump_json,
    load_events,
    load_json_records,
    names_similar,
    normalize_event_name,
    parse_iso_date,
    slugify,
    stable_event_id,
    website_key,
)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Deduplicate food-event records and merge complementary sources."
    )
    parser.add_argument("--input", required=True, help="JSON file of newly discovered events")
    parser.add_argument(
        "--existing-dir",
        help="Directory of existing event Markdown files",
    )
    parser.add_argument("--output", required=True, help="JSON file for merged results")
    parser.add_argument(
        "--uncertain-output",
        help="Optional JSON file for uncertain matches that were not merged",
    )
    return parser.parse_args(argv)


def edition_year(record: dict) -> int | None:
    start = parse_iso_date(record.get("start_date"))
    if start:
        return start.year
    name = str(record.get("event_name") or "")
    for token in name.split():
        if token.isdigit() and len(token) == 4:
            return int(token)
    year = record.get("edition_year")
    if isinstance(year, int):
        return year
    return None


def location_key(record: dict) -> str:
    city = slugify(str(record.get("city") or ""))
    venue = slugify(str(record.get("venue") or ""))
    return f"{city}|{venue}"


def dates_compatible(left: dict, right: dict) -> bool:
    left_start = parse_iso_date(left.get("start_date"))
    right_start = parse_iso_date(right.get("start_date"))
    left_end = parse_iso_date(left.get("end_date")) or left_start
    right_end = parse_iso_date(right.get("end_date")) or right_start
    if left_start is None or right_start is None:
        return True
    if left_end is None:
        left_end = left_start
    if right_end is None:
        right_end = right_start
    return left_start <= right_end and right_start <= left_end


def same_edition(left: dict, right: dict) -> bool:
    left_year = edition_year(left)
    right_year = edition_year(right)
    if left_year and right_year and left_year != right_year:
        return False
    return True


def independently_bookable(record: dict) -> bool:
    tags = record.get("tags") or []
    if isinstance(tags, str):
        tags = [tags]
    return any(
        str(tag).lower() in {"independently-bookable", "separate-occurrence"}
        for tag in tags
    )


def match_strength(left: dict, right: dict) -> str:
    """Return duplicate, uncertain, or distinct."""
    if left.get("event_id") and left.get("event_id") == right.get("event_id"):
        return "duplicate"
    if not same_edition(left, right):
        return "distinct"
    if independently_bookable(left) or independently_bookable(right):
        if parse_iso_date(left.get("start_date")) != parse_iso_date(right.get("start_date")):
            return "distinct"
    name_match = names_similar(
        str(left.get("event_name") or ""),
        str(right.get("event_name") or ""),
    )
    exact_name = normalize_event_name(str(left.get("event_name") or "")) == normalize_event_name(
        str(right.get("event_name") or "")
    )
    same_city = slugify(str(left.get("city") or "")) == slugify(str(right.get("city") or ""))
    same_venue = slugify(str(left.get("venue") or "")) and slugify(
        str(left.get("venue") or "")
    ) == slugify(str(right.get("venue") or ""))
    same_site = website_key(left.get("official_website")) and website_key(
        left.get("official_website")
    ) == website_key(right.get("official_website"))
    same_org = slugify(str(left.get("organizer") or "")) and slugify(
        str(left.get("organizer") or "")
    ) == slugify(str(right.get("organizer") or ""))
    overlapping_dates = dates_compatible(left, right)

    if exact_name and same_city and overlapping_dates and (same_venue or same_site or same_org or not left.get("venue") or not right.get("venue")):
        return "duplicate"
    if name_match and same_city and overlapping_dates and (same_venue or same_site):
        return "duplicate"
    if exact_name and same_city and overlapping_dates:
        return "duplicate"
    if name_match and same_city and overlapping_dates:
        return "uncertain"
    if same_site and overlapping_dates and same_city:
        return "uncertain"
    if exact_name and same_venue and overlapping_dates:
        return "uncertain"
    return "distinct"


def merge_values(primary: dict, secondary: dict) -> dict:
    merged = dict(primary)
    for key, value in secondary.items():
        if key.startswith("_"):
            continue
        current = merged.get(key)
        if key == "source_urls":
            urls = []
            for item in _as_list(current) + _as_list(value):
                if item and item not in urls:
                    urls.append(item)
            merged[key] = urls
            continue
        if key == "tags":
            tags = []
            for item in _as_list(current) + _as_list(value):
                if item and item not in tags:
                    tags.append(item)
            merged[key] = tags
            continue
        if current in (None, "", [], "Unknown", "Not published") and value not in (
            None,
            "",
            [],
        ):
            merged[key] = value
    if not merged.get("event_id"):
        merged["event_id"] = primary.get("event_id") or secondary.get("event_id")
    return merged


def _as_list(value) -> list:
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def assign_id(record: dict) -> dict:
    updated = dict(record)
    if updated.get("event_id"):
        return updated
    year = edition_year(updated)
    updated["event_id"] = stable_event_id(
        str(updated.get("event_name") or "event"),
        str(updated.get("city") or ""),
        organizer=updated.get("organizer"),
        edition_year=year,
        official_website=updated.get("official_website"),
    )
    return updated


def deduplicate(
    incoming: list[dict],
    existing: list[dict] | None = None,
) -> tuple[list[dict], list[dict]]:
    existing = existing or []
    merged: list[dict] = [assign_id(dict(item)) for item in existing]
    uncertain: list[dict] = []

    for raw in incoming:
        candidate = assign_id(dict(raw))
        duplicate_index = None
        for index, current in enumerate(merged):
            strength = match_strength(current, candidate)
            if strength == "duplicate":
                duplicate_index = index
                break
            if strength == "uncertain":
                uncertain.append(
                    {
                        "left_event_id": current.get("event_id"),
                        "left_event_name": current.get("event_name"),
                        "right_event_id": candidate.get("event_id"),
                        "right_event_name": candidate.get("event_name"),
                        "reason": "Possible duplicate; not merged automatically.",
                    }
                )
        if duplicate_index is None:
            merged.append(candidate)
            continue
        current = merged[duplicate_index]
        kept_id = current.get("event_id") or candidate.get("event_id")
        combined = merge_values(current, candidate)
        combined["event_id"] = kept_id
        merged[duplicate_index] = combined
    return merged, uncertain


def load_existing(directory: Path) -> list[dict]:
    records = []
    for event in load_events(directory):
        record = {key: value for key, value in event.items() if not key.startswith("_")}
        records.append(record)
    return records


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    input_path = Path(args.input)
    output_path = Path(args.output)
    try:
        incoming = load_json_records(input_path)
        existing = []
        if args.existing_dir:
            existing_dir = Path(args.existing_dir)
            if not existing_dir.exists():
                existing = []
            else:
                existing = load_existing(existing_dir)
        merged, uncertain = deduplicate(incoming, existing)
        dump_json(output_path, {"events": merged, "uncertain_matches": uncertain})
        if args.uncertain_output:
            dump_json(Path(args.uncertain_output), uncertain)
        print(
            json.dumps(
                {
                    "incoming": len(incoming),
                    "existing": len(existing),
                    "unique": len(merged),
                    "uncertain": len(uncertain),
                }
            )
        )
        return 0
    except (OSError, json.JSONDecodeError, EventLibError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
