#!/usr/bin/env python3
"""Validate generated food-event research files."""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlparse

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from eventlib import (
    APPLICATION_PROGRESS_VALUES,
    APPLICATION_STATUSES,
    CONFIDENCE_VALUES,
    REQUIRED_FRONTMATTER,
    EventLibError,
    list_event_files,
    parse_event_file,
    parse_iso_date,
    priority_for_score,
    research_paths,
)

LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
DATE_FIELDS = (
    "start_date",
    "end_date",
    "application_opening_date",
    "application_deadline",
    "first_discovered",
    "last_verified",
    "next_verification",
)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate food-event research output.")
    parser.add_argument("--research-dir", required=True, help="Research output directory")
    return parser.parse_args(argv)


def add_error(errors: list[str], message: str) -> None:
    errors.append(message)


def validate_frontmatter(event: dict, errors: list[str]) -> None:
    path = event.get("markdown_file")
    for field in REQUIRED_FRONTMATTER:
        if field not in event or event.get(field) in ("",):
            add_error(errors, f"{path}: missing required field {field}")
    status = event.get("application_status")
    if status not in APPLICATION_STATUSES:
        add_error(errors, f"{path}: invalid application_status {status!r}")
    progress = event.get("application_progress")
    if progress not in APPLICATION_PROGRESS_VALUES:
        add_error(errors, f"{path}: invalid application_progress {progress!r}")
    confidence = event.get("confidence")
    if confidence not in CONFIDENCE_VALUES:
        add_error(errors, f"{path}: invalid confidence {confidence!r}")
    score = event.get("opportunity_score")
    if not isinstance(score, int) or score < 0 or score > 100:
        add_error(errors, f"{path}: opportunity_score must be an integer from 0 to 100")
    else:
        expected_priority = priority_for_score(score)
        if event.get("priority") != expected_priority:
            add_error(
                errors,
                f"{path}: priority {event.get('priority')!r} does not match score {score}",
            )
    sources = event.get("source_urls")
    if not isinstance(sources, list) or not sources:
        add_error(errors, f"{path}: at least one source URL is required")
    else:
        for url in sources:
            parsed = urlparse(str(url))
            if parsed.scheme not in {"http", "https"} or not parsed.netloc:
                add_error(errors, f"{path}: invalid source URL {url!r}")
    for field in DATE_FIELDS:
        value = event.get(field)
        if value in (None, ""):
            continue
        if parse_iso_date(value) is None:
            add_error(errors, f"{path}: {field} is not an ISO 8601 date: {value!r}")
    event_id = event.get("event_id")
    if not event_id or not str(event_id).startswith("evt-"):
        add_error(errors, f"{path}: event_id must be a stable evt- identifier")


def validate_links(research_dir: Path, markdown_path: Path, errors: list[str]) -> None:
    text = markdown_path.read_text(encoding="utf-8")
    for match in LINK_RE.finditer(text):
        target = match.group(1).strip()
        if target.startswith(("http://", "https://", "mailto:")):
            continue
        if target.startswith("#"):
            continue
        relative = unquote(target.split("#", 1)[0])
        resolved = (markdown_path.parent / relative).resolve()
        try:
            resolved.relative_to(research_dir.resolve())
        except ValueError:
            add_error(errors, f"{markdown_path.name}: link leaves the research directory: {target}")
            continue
        if not resolved.exists():
            add_error(errors, f"{markdown_path.name}: broken relative link {target}")


def load_csv_rows(path: Path, errors: list[str]) -> list[dict]:
    if not path.exists():
        add_error(errors, "event-opportunities.csv is missing")
        return []
    try:
        with path.open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            return list(reader)
    except csv.Error as exc:
        add_error(errors, f"CSV is invalid: {exc}")
        return []


def load_json_rows(path: Path, errors: list[str]) -> list[dict]:
    if not path.exists():
        add_error(errors, "event-opportunities.json is missing")
        return []
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        add_error(errors, f"JSON is invalid: {exc}")
        return []
    if not isinstance(payload, list):
        add_error(errors, "JSON export must be an array of event objects")
        return []
    return payload


def validate_research(research_dir: Path) -> list[str]:
    errors: list[str] = []
    paths = research_paths(research_dir)
    if not research_dir.exists():
        return [f"Research directory not found: {research_dir}"]
    if not paths["readme"].exists():
        add_error(errors, "README.md is missing")
    if not paths["deadlines"].exists():
        add_error(errors, "deadlines.md is missing")
    if not paths["events"].exists():
        add_error(errors, "events directory is missing")
        return errors

    event_files = list_event_files(paths["events"])
    filenames = [path.name for path in event_files]
    if len(filenames) != len(set(filenames)):
        add_error(errors, "Duplicate event filenames detected")

    events = []
    ids: dict[str, str] = {}
    for path in event_files:
        try:
            event = parse_event_file(path)
        except EventLibError as exc:
            add_error(errors, f"{path.name}: {exc}")
            continue
        events.append(event)
        validate_frontmatter(event, errors)
        event_id = str(event.get("event_id") or "")
        if event_id in ids:
            add_error(errors, f"Duplicate event_id {event_id} in {ids[event_id]} and {path.name}")
        elif event_id:
            ids[event_id] = path.name
        body = event.get("_body") or ""
        if f"](../README.md)" not in body and "[← Back to event overview](../README.md)" not in body:
            add_error(errors, f"{path.name}: missing overview backlink")
        validate_links(research_dir, path, errors)

    if paths["readme"].exists():
        readme = paths["readme"].read_text(encoding="utf-8")
        for event in events:
            link = f"(events/{event['markdown_file']})"
            if link not in readme:
                add_error(errors, f"README.md does not link to {event['markdown_file']}")
        validate_links(research_dir, paths["readme"], errors)

    if paths["deadlines"].exists():
        deadlines = paths["deadlines"].read_text(encoding="utf-8")
        for event in events:
            if parse_iso_date(event.get("application_deadline")):
                link = f"(events/{event['markdown_file']})"
                if link not in deadlines:
                    add_error(
                        errors,
                        f"deadlines.md does not include deadline event {event['markdown_file']}",
                    )
        validate_links(research_dir, paths["deadlines"], errors)

    csv_rows = load_csv_rows(paths["csv"], errors)
    json_rows = load_json_rows(paths["json"], errors)
    if len(events) != len(event_files):
        add_error(errors, "Some event files could not be parsed")
    if csv_rows and len(csv_rows) != len(events):
        add_error(
            errors,
            f"CSV row count {len(csv_rows)} does not match event file count {len(events)}",
        )
    if not csv_rows and events:
        add_error(errors, "CSV export has no event rows")
    if len(json_rows) != len(events):
        add_error(
            errors,
            f"JSON object count {len(json_rows)} does not match event file count {len(events)}",
        )
    csv_ids = {row.get("event_id") for row in csv_rows}
    json_ids = {row.get("event_id") for row in json_rows}
    file_ids = {event.get("event_id") for event in events}
    if events and csv_ids != file_ids:
        add_error(errors, "CSV event_id values do not match event files")
    if json_ids != file_ids:
        add_error(errors, "JSON event_id values do not match event files")
    return errors


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    research_dir = Path(args.research_dir)
    try:
        errors = validate_research(research_dir)
    except OSError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    if errors:
        print("Validation failed:")
        for item in errors:
            print(f"- {item}")
        return 1
    print("Validation passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
