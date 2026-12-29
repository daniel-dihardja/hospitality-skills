#!/usr/bin/env python3
"""Generate README.md and deadlines.md from individual event Markdown files."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from eventlib import (
    ACTIONABLE_STATUSES,
    EventLibError,
    days_remaining,
    load_events,
    parse_iso_date,
    research_paths,
)


STATUS_ORDER = {
    "OPEN": 0,
    "UPCOMING": 1,
    "WAITLIST": 2,
    "CONTACT REQUIRED": 3,
    "MONITOR": 4,
    "RECURRING / UNCONFIRMED": 5,
    "CLOSED": 6,
    "NOT ELIGIBLE": 7,
    "CANCELLED": 8,
}

CONFIDENCE_ORDER = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate the food-event overview and deadline files."
    )
    parser.add_argument("--research-dir", required=True, help="Research output directory")
    parser.add_argument("--city", default="", help="City or geographic area")
    parser.add_argument("--country", default="", help="Country")
    parser.add_argument("--period", default="", help="Requested time period label")
    parser.add_argument("--start-date", default="", help="Interpreted start date")
    parser.add_argument("--end-date", default="", help="Interpreted end date")
    parser.add_argument("--radius", default="Requested city", help="Search radius")
    parser.add_argument("--business-name", default="Unknown", help="Business name")
    parser.add_argument("--cuisine", default="Unknown", help="Cuisine")
    parser.add_argument(
        "--business-summary",
        default="",
        help="Short business profile summary",
    )
    parser.add_argument(
        "--coverage",
        default="",
        help="Optional research coverage notes",
    )
    parser.add_argument(
        "--today",
        default="",
        help="Override the current date as YYYY-MM-DD",
    )
    return parser.parse_args(argv)


def current_date(value: str) -> date:
    if value:
        parsed = parse_iso_date(value)
        if not parsed:
            raise EventLibError(f"Invalid --today value: {value}")
        return parsed
    return date.today()


def event_link(event: dict) -> str:
    name = event.get("event_name") or event.get("markdown_file") or "Event"
    filename = event.get("markdown_file")
    return f"[{name}](events/{filename})"


def display(value, fallback: str = "Unknown") -> str:
    if value in (None, "", []):
        return fallback
    return str(value)


def score_value(event: dict) -> int:
    score = event.get("opportunity_score")
    try:
        return int(score)
    except (TypeError, ValueError):
        return -1


def sort_events(events: list[dict], today: date) -> list[dict]:
    def key(event: dict):
        status = str(event.get("application_status") or "")
        remaining = days_remaining(event.get("application_deadline"), today)
        urgency = remaining if remaining is not None and remaining >= 0 else 9999
        return (
            STATUS_ORDER.get(status, 99),
            -score_value(event),
            CONFIDENCE_ORDER.get(str(event.get("confidence") or ""), 9),
            urgency,
            str(event.get("start_date") or "9999-99-99"),
            str(event.get("event_name") or ""),
        )

    return sorted(events, key=key)


def recommended(events: list[dict]) -> list[dict]:
    return [
        event
        for event in events
        if str(event.get("application_status") or "") in ACTIONABLE_STATUSES
    ]


def submitted_count(events: list[dict]) -> int:
    submitted = {
        "applied",
        "waitlisted",
        "accepted",
        "rejected",
        "payment-pending",
        "paid",
        "confirmed",
        "completed",
    }
    return sum(1 for event in events if event.get("application_progress") in submitted)


def confirmed_participation_count(events: list[dict]) -> int:
    return sum(
        1
        for event in events
        if event.get("application_progress") in {"confirmed", "paid", "completed"}
    )


def table(headers: list[str], rows: list[list[str]]) -> str:
    aligns = []
    for header in headers:
        if header.lower() in {"score", "days remaining"}:
            aligns.append("---:")
        else:
            aligns.append("---")
    lines = [
        "| " + " | ".join(headers) + " |",
        "|" + "|".join(aligns) + "|",
    ]
    if not rows:
        empty = ["None found"] + [""] * (len(headers) - 1)
        lines.append("| " + " | ".join(empty) + " |")
        return "\n".join(lines)
    for row in rows:
        lines.append("| " + " | ".join(row) + " |")
    return "\n".join(lines)


def render_overview(
    events: list[dict],
    *,
    city: str,
    country: str,
    period: str,
    start_date: str,
    end_date: str,
    radius: str,
    business_name: str,
    cuisine: str,
    business_summary: str,
    coverage: str,
    today: date,
) -> str:
    ordered = sort_events(events, today)
    confirmed = [
        event
        for event in events
        if str(event.get("application_status") or "") != "RECURRING / UNCONFIRMED"
    ]
    counts = {
        "Total unique events": len(events),
        "Confirmed events": len(confirmed),
        "Open applications": _count(events, "OPEN"),
        "Upcoming applications": _count(events, "UPCOMING"),
        "Contact required": _count(events, "CONTACT REQUIRED"),
        "Events to monitor": _count(events, "MONITOR"),
        "Unconfirmed recurring events": _count(events, "RECURRING / UNCONFIRMED"),
        "Waitlist opportunities": _count(events, "WAITLIST"),
        "Closed applications": _count(events, "CLOSED"),
        "Ineligible events": _count(events, "NOT ELIGIBLE"),
        "Cancelled events": _count(events, "CANCELLED"),
        "Deadlines within 7 days": _deadline_window(events, today, 0, 7),
        "Deadlines within 30 days": _deadline_window(events, today, 0, 30),
        "Applications submitted": submitted_count(events),
        "Confirmed participation": confirmed_participation_count(events),
    }
    top = recommended(ordered)[:10]
    urgent = _urgent_actions(ordered, today)
    lines = [
        f"# Food Event Research — {city or 'Unknown'} — {period or 'Unknown'}",
        "",
        "## Research Information",
        "",
        "| Information | Value |",
        "|---|---|",
        f"| City | {city or 'Unknown'} |",
        f"| Country | {country or 'Unknown'} |",
        f"| Search period | {period or 'Unknown'} |",
        f"| Start date | {start_date or 'Unknown'} |",
        f"| End date | {end_date or 'Unknown'} |",
        f"| Search radius | {radius or 'Requested city'} |",
        f"| Business name | {business_name or 'Unknown'} |",
        f"| Cuisine | {cuisine or 'Unknown'} |",
        f"| Last research date | {today.isoformat()} |",
        "",
        "[View application deadlines](deadlines.md)",
        "",
        "[CSV export](event-opportunities.csv)",
        "",
        "[JSON export](event-opportunities.json)",
        "",
        "## Business Profile Summary",
        "",
        business_summary.strip()
        or "Business profile details were used as supplied. Unknown optional details were left unspecified.",
        "",
        "## Research Summary",
        "",
        "| Metric | Count |",
        "|---|---:|",
    ]
    for metric, count in counts.items():
        lines.append(f"| {metric} | {count} |")
    lines.extend(
        [
            "",
            "## Top Recommended Opportunities",
            "",
            table(
                ["Rank", "Event", "Date", "Status", "Deadline", "Fee", "Score"],
                [
                    [
                        str(index),
                        event_link(event),
                        display(event.get("start_date"), "tbd"),
                        display(event.get("application_status")),
                        display(event.get("application_deadline"), "Not published"),
                        display(event.get("participation_fee"), "Not published"),
                        display(event.get("opportunity_score"), ""),
                    ]
                    for index, event in enumerate(top, start=1)
                ],
            ),
            "",
            "## Urgent Actions",
            "",
        ]
    )
    if urgent:
        lines.extend(f"- {item}" for item in urgent)
    else:
        lines.append("- No urgent verified deadlines or organizer contacts were identified.")
    lines.extend(
        [
            "",
            "## Open Applications",
            "",
            table(
                ["Event", "Date", "Deadline", "Fee", "Score", "Apply"],
                [
                    [
                        event_link(event),
                        display(event.get("start_date"), "tbd"),
                        display(event.get("application_deadline"), "Not published"),
                        display(event.get("participation_fee"), "Not published"),
                        display(event.get("opportunity_score"), ""),
                        _apply_cell(event),
                    ]
                    for event in ordered
                    if event.get("application_status") == "OPEN"
                ],
            ),
            "",
            "## Upcoming Applications",
            "",
            table(
                ["Event", "Date", "Application opens", "Score"],
                [
                    [
                        event_link(event),
                        display(event.get("start_date"), "tbd"),
                        display(event.get("application_opening_date"), "Not published"),
                        display(event.get("opportunity_score"), ""),
                    ]
                    for event in ordered
                    if event.get("application_status") == "UPCOMING"
                ],
            ),
            "",
            "## Direct Contact Required",
            "",
            table(
                ["Event", "Date", "Organizer", "Contact", "Score"],
                [
                    [
                        event_link(event),
                        display(event.get("start_date"), "tbd"),
                        display(event.get("organizer"), "Unknown"),
                        display(
                            event.get("contact_email") or event.get("contact_phone"),
                            "Unknown",
                        ),
                        display(event.get("opportunity_score"), ""),
                    ]
                    for event in ordered
                    if event.get("application_status") == "CONTACT REQUIRED"
                ],
            ),
            "",
            "## Events to Monitor",
            "",
            table(
                ["Event", "Date", "Reason", "Check again"],
                [
                    [
                        event_link(event),
                        display(event.get("start_date"), "tbd"),
                        "Vendor information has not yet been published.",
                        display(event.get("next_verification"), "Unknown"),
                    ]
                    for event in ordered
                    if event.get("application_status") == "MONITOR"
                ],
            ),
            "",
            "## Recurring or Unconfirmed Events",
            "",
            table(
                ["Event", "Previous edition", "Expected period", "Evidence"],
                [
                    [
                        event_link(event),
                        display(event.get("last_verified"), "Historical edition"),
                        period or display(event.get("start_date"), "Unknown"),
                        _sources_cell(event),
                    ]
                    for event in ordered
                    if event.get("application_status") == "RECURRING / UNCONFIRMED"
                ],
            ),
            "",
            "## Waitlist Opportunities",
            "",
            table(
                ["Event", "Date", "Waitlist link", "Score"],
                [
                    [
                        event_link(event),
                        display(event.get("start_date"), "tbd"),
                        _apply_cell(event),
                        display(event.get("opportunity_score"), ""),
                    ]
                    for event in ordered
                    if event.get("application_status") == "WAITLIST"
                ],
            ),
            "",
            "## Closed Applications",
            "",
            table(
                ["Event", "Date", "Deadline", "Notes"],
                [
                    [
                        event_link(event),
                        display(event.get("start_date"), "tbd"),
                        display(event.get("application_deadline"), "Not published"),
                        "Applications are closed.",
                    ]
                    for event in ordered
                    if event.get("application_status") == "CLOSED"
                ],
            ),
            "",
            "## Ineligible or Cancelled Events",
            "",
            table(
                ["Event", "Date", "Reason"],
                [
                    [
                        event_link(event),
                        display(event.get("start_date"), "tbd"),
                        display(event.get("application_status")),
                    ]
                    for event in ordered
                    if event.get("application_status") in {"NOT ELIGIBLE", "CANCELLED"}
                ],
            ),
            "",
            "## Research Coverage",
            "",
            coverage.strip()
            or (
                "Categories, languages, and sources used during research should be "
                "recorded here after each run. Unknown participation details remain "
                "unverified until an official source is found."
            ),
            "",
        ]
    )
    return "\n".join(lines)


def render_deadlines(events: list[dict], *, city: str, period: str, today: date) -> str:
    dated = []
    unpublished = []
    openings = []
    expired = []
    for event in events:
        deadline = parse_iso_date(event.get("application_deadline"))
        opening = parse_iso_date(event.get("application_opening_date"))
        if opening and opening >= today and event.get("application_status") in {
            "UPCOMING",
            "MONITOR",
        }:
            openings.append(event)
        if deadline is None:
            unpublished.append(event)
            continue
        remaining = (deadline - today).days
        if remaining < 0 or event.get("application_status") == "CLOSED":
            expired.append((deadline, remaining, event))
        else:
            dated.append((deadline, remaining, event))
    dated.sort(key=lambda item: (item[0], str(item[2].get("event_name") or "")))
    expired.sort(key=lambda item: (item[0], str(item[2].get("event_name") or "")))
    openings.sort(
        key=lambda event: (
            str(event.get("application_opening_date") or "9999-99-99"),
            str(event.get("event_name") or ""),
        )
    )
    unpublished.sort(key=lambda event: str(event.get("event_name") or ""))

    def deadline_rows(items):
        rows = []
        for deadline, remaining, event in items:
            action = "Apply" if event.get("application_status") == "OPEN" else "Review"
            if event.get("application_url"):
                action = f"[{action}]({event.get('application_url')})"
            rows.append(
                [
                    deadline.isoformat(),
                    str(remaining),
                    event_link(event),
                    display(event.get("application_status")),
                    action,
                ]
            )
        return rows

    buckets = {
        "urgent": [item for item in dated if 0 <= item[1] <= 7],
        "d14": [item for item in dated if 8 <= item[1] <= 14],
        "d30": [item for item in dated if 15 <= item[1] <= 30],
        "d60": [item for item in dated if 31 <= item[1] <= 60],
        "later": [item for item in dated if item[1] > 60],
    }
    lines = [
        f"# Application Deadlines — {city or 'Unknown'} — {period or 'Unknown'}",
        "",
        "[← Back to overview](README.md)",
        "",
        f"Generated on: {today.isoformat()}",
        "",
        "## Urgent — Within 7 Days",
        "",
        table(
            ["Deadline", "Days remaining", "Event", "Status", "Action"],
            deadline_rows(buckets["urgent"]),
        ),
        "",
        "## Within 8–14 Days",
        "",
        table(
            ["Deadline", "Days remaining", "Event", "Status", "Action"],
            deadline_rows(buckets["d14"]),
        ),
        "",
        "## Within 15–30 Days",
        "",
        table(
            ["Deadline", "Days remaining", "Event", "Status", "Action"],
            deadline_rows(buckets["d30"]),
        ),
        "",
        "## Within 31–60 Days",
        "",
        table(
            ["Deadline", "Days remaining", "Event", "Status", "Action"],
            deadline_rows(buckets["d60"]),
        ),
        "",
        "## More Than 60 Days",
        "",
        table(
            ["Deadline", "Days remaining", "Event", "Status", "Action"],
            deadline_rows(buckets["later"]),
        ),
        "",
        "## Upcoming Application Openings",
        "",
        table(
            ["Opening date", "Event", "Recommended action"],
            [
                [
                    display(event.get("application_opening_date")),
                    event_link(event),
                    "Check the organizer page when applications open.",
                ]
                for event in openings
            ],
        ),
        "",
        "## Deadline Not Published",
        "",
        table(
            ["Event", "Application status", "Recommended check date"],
            [
                [
                    event_link(event),
                    display(event.get("application_status")),
                    display(event.get("next_verification"), "Unknown"),
                ]
                for event in unpublished
            ],
        ),
        "",
        "## Expired Deadlines",
        "",
        table(
            ["Deadline", "Event", "Notes"],
            [
                [
                    deadline.isoformat(),
                    event_link(event),
                    "Historical or expired deadline. Do not treat as currently open.",
                ]
                for deadline, _remaining, event in expired
            ],
        ),
        "",
    ]
    return "\n".join(lines)


def _count(events: list[dict], status: str) -> int:
    return sum(1 for event in events if event.get("application_status") == status)


def _deadline_window(events: list[dict], today: date, start: int, end: int) -> int:
    total = 0
    for event in events:
        remaining = days_remaining(event.get("application_deadline"), today)
        if remaining is None:
            continue
        if start <= remaining <= end and event.get("application_status") not in {
            "CLOSED",
            "CANCELLED",
            "NOT ELIGIBLE",
        }:
            total += 1
    return total


def _urgent_actions(events: list[dict], today: date) -> list[str]:
    actions = []
    for event in events:
        remaining = days_remaining(event.get("application_deadline"), today)
        if remaining is not None and 0 <= remaining <= 14 and event.get(
            "application_status"
        ) in ACTIONABLE_STATUSES:
            actions.append(
                f"{event_link(event)}: application deadline {event.get('application_deadline')} "
                f"({remaining} days remaining)."
            )
        elif event.get("application_status") == "OPEN":
            actions.append(f"{event_link(event)}: applications are open; review and apply.")
        elif event.get("application_status") == "CONTACT REQUIRED":
            contact = event.get("contact_email") or event.get("organizer") or "the organizer"
            actions.append(f"{event_link(event)}: contact {contact} to confirm vendor participation.")
    return actions[:12]


def _apply_cell(event: dict) -> str:
    url = event.get("application_url")
    if url:
        return f"[Apply]({url})"
    return "Not published"


def _sources_cell(event: dict) -> str:
    urls = event.get("source_urls") or []
    if isinstance(urls, str):
        urls = [urls]
    if not urls:
        return "Unknown"
    return urls[0]


def generate_index(
    research_dir: Path,
    *,
    city: str = "",
    country: str = "",
    period: str = "",
    start_date: str = "",
    end_date: str = "",
    radius: str = "Requested city",
    business_name: str = "Unknown",
    cuisine: str = "Unknown",
    business_summary: str = "",
    coverage: str = "",
    today: date | None = None,
) -> dict:
    paths = research_paths(research_dir)
    research_dir.mkdir(parents=True, exist_ok=True)
    paths["events"].mkdir(parents=True, exist_ok=True)
    events = load_events(paths["events"])
    today = today or date.today()
    if not city and events:
        city = str(events[0].get("city") or "")
    if not country and events:
        country = str(events[0].get("country") or "")
    readme = render_overview(
        events,
        city=city,
        country=country,
        period=period,
        start_date=start_date,
        end_date=end_date,
        radius=radius,
        business_name=business_name,
        cuisine=cuisine,
        business_summary=business_summary,
        coverage=coverage,
        today=today,
    )
    deadlines = render_deadlines(events, city=city, period=period, today=today)
    paths["readme"].write_text(readme, encoding="utf-8")
    paths["deadlines"].write_text(deadlines, encoding="utf-8")
    return {"events": len(events), "readme": str(paths["readme"]), "deadlines": str(paths["deadlines"])}


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        result = generate_index(
            Path(args.research_dir),
            city=args.city,
            country=args.country,
            period=args.period,
            start_date=args.start_date,
            end_date=args.end_date,
            radius=args.radius,
            business_name=args.business_name,
            cuisine=args.cuisine,
            business_summary=args.business_summary,
            coverage=args.coverage,
            today=current_date(args.today),
        )
        print(json.dumps(result))
        return 0
    except (OSError, EventLibError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
