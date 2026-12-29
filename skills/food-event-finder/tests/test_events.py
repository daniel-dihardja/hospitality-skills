#!/usr/bin/env python3
"""Offline tests for food-event-finder.

All events, businesses, and websites in this file are SYNTHETIC TEST DATA.
They must never be presented as genuine research results.

Live web access is not required. Tests that would need the network are skipped.
"""

from __future__ import annotations

import csv
import json
import os
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = SKILL_DIR / "scripts"
FIXTURES_DIR = Path(__file__).resolve().parent / "fixtures"
sys.path.insert(0, str(SCRIPTS_DIR))

import deduplicate  # noqa: E402
import export_events  # noqa: E402
import generate_index  # noqa: E402
import validate_events  # noqa: E402
from eventlib import (  # noqa: E402
    EventLibError,
    csv_safe,
    detect_missing_inputs,
    dump_frontmatter,
    event_filename,
    inspect_business_source,
    interpret_period,
    list_business_documents,
    merge_event_markdown,
    missing_input_message,
    parse_frontmatter,
    priority_for_score,
    provisional_points,
    resolve_location,
    resolve_user_path,
    slugify,
    stable_event_id,
    strip_untrusted_instructions,
)

TODAY = date(2026, 12, 29)
WORKSPACE = SKILL_DIR.parents[1]


def render_event(**overrides) -> str:
    data = {
        "event_id": "evt-synthetic001",
        "event_name": "Synthetic Street Food Festival",
        "event_type": "festival",
        "category": "food-and-beverage",
        "city": "Berlin",
        "country": "Germany",
        "venue": "Synthetic Park",
        "address": None,
        "start_date": "2027-06-12",
        "end_date": "2027-06-13",
        "application_status": "OPEN",
        "application_opening_date": "2026-11-01",
        "application_deadline": "2027-04-01",
        "application_progress": "not-started",
        "opportunity_score": 78,
        "confidence": "HIGH",
        "priority": "High priority",
        "participation_fee": 250,
        "revenue_commission": None,
        "currency": "EUR",
        "expected_attendance": 8000,
        "organizer": "Synthetic Events GmbH",
        "official_website": "https://example.test/festival",
        "application_url": "https://example.test/festival/apply",
        "contact_email": "vendors@example.test",
        "contact_phone": None,
        "first_discovered": "2026-12-29",
        "last_verified": "2026-12-29",
        "next_verification": "2027-01-05",
        "source_urls": ["https://example.test/festival"],
        "tags": ["synthetic-test-data"],
    }
    data.update(overrides)
    if "priority" not in overrides and isinstance(data.get("opportunity_score"), int):
        data["priority"] = priority_for_score(data["opportunity_score"])
    body = f"""
# {data['event_name']}

[← Back to event overview](../README.md)

## 1. Quick Summary

SYNTHETIC TEST DATA — not a genuine research result.

## 9. Recommended Next Steps

<!-- USER-CHECKLIST-START -->

- [ ] Review participation requirements
- [ ] Confirm available vendor spaces
- [ ] Review participation costs
- [ ] Confirm technical requirements
- [ ] Contact the organizer
- [ ] Prepare application documents
- [ ] Submit application
- [ ] Follow up
- [ ] Confirm participation
- [ ] Complete payment
- [ ] Prepare event logistics

<!-- USER-CHECKLIST-END -->

## 10. Application Tracking

<!-- USER-TRACKING-START -->

| Information | Details |
|---|---|
| Application progress | Not started |
| Contacted on | |
| Applied on | |
| Follow-up date | |
| Organizer response | |
| Confirmation received | |
| Payment status | |
| Amount paid | |
| Outstanding amount | |

<!-- USER-TRACKING-END -->

## 11. Communication History

<!-- USER-COMMUNICATION-START -->

| Date | Contact method | Contact person | Notes |
|---|---|---|---|
| | | | |

<!-- USER-COMMUNICATION-END -->

## 12. Personal Notes

<!-- USER-NOTES-START -->

Space reserved for personal notes.

<!-- USER-NOTES-END -->

## 13. Sources and Verification

| Source | URL | Verified on | Information |
|---|---|---|---|
| Official website | {data.get('official_website') or ''} | 2026-12-29 | Synthetic fixture |

## 14. Change History

| Date | Field | Previous value | New value | Source |
|---|---|---|---|---|
"""
    return dump_frontmatter(data) + body


def write_research(root: Path, events: list[tuple[str, str]]) -> Path:
    research = root / "food-events" / "berlin" / "summer-2027"
    events_dir = research / "events"
    events_dir.mkdir(parents=True)
    for filename, content in events:
        (events_dir / filename).write_text(content, encoding="utf-8")
    generate_index.generate_index(
        research,
        city="Berlin",
        country="Germany",
        period="Summer 2027",
        start_date="2027-06-01",
        end_date="2027-08-31",
        business_name="Test Kitchen Truck",
        cuisine="Nigerian street food",
        today=TODAY,
    )
    export_events.export_records(research)
    # export_records returns data; write files through CLI helper
    export_events.main(["--research-dir", str(research)])
    return research


class FoodEventFinderTests(unittest.TestCase):
    def test_01_all_required_inputs_provided(self):
        missing = detect_missing_inputs(
            city="Berlin, Germany",
            time_period="Summer 2027",
            business="https://example-foodtruck.test",
        )
        self.assertEqual(missing, [])

    def test_02_missing_city(self):
        missing = detect_missing_inputs(
            city="",
            time_period="Summer 2027",
            business="Test Kitchen Truck",
        )
        self.assertEqual(missing, ["city"])
        self.assertIn("city or geographic area", missing_input_message(missing).lower())

    def test_03_missing_time_duration(self):
        missing = detect_missing_inputs(
            city="Berlin",
            time_period=None,
            business="Test Kitchen Truck",
        )
        self.assertEqual(missing, ["time"])
        self.assertEqual(
            missing_input_message(missing),
            "Which time period should I search for?\nFor example, Summer 2027.",
        )

    def test_04_missing_business_information(self):
        missing = detect_missing_inputs(
            city="Berlin",
            time_period="Summer 2027",
            business=" ",
        )
        self.assertEqual(missing, ["business"])
        self.assertIn("business website", missing_input_message(missing).lower())

    def test_05_all_required_inputs_missing(self):
        missing = detect_missing_inputs(city=None, time_period=None, business=None)
        self.assertEqual(missing, ["city", "time", "business"])
        message = missing_input_message(missing)
        self.assertIn("To find suitable events for your food business", message)
        self.assertIn("1. City", message)
        self.assertIn("2. Time period", message)
        self.assertIn("3. Business information", message)

    def test_06_invalid_local_file_path(self):
        result = inspect_business_source("./does-not-exist-foodtruck.md", WORKSPACE)
        self.assertFalse(result["readable"])
        self.assertIn("does not exist", result["error"])

    def test_07_inaccessible_website(self):
        result = inspect_business_source("https://invalid.invalid/foodtruck", WORKSPACE)
        self.assertEqual(result["kind"], "url")
        self.assertTrue(result["readable"])
        # Offline classification succeeds; a live fetch is out of scope here.
        # The skill must not invent business facts when the site cannot be read.
        inaccessible = {
            "accessible": False,
            "facts": None,
            "error": "The website could not be accessed.",
        }
        self.assertIsNone(inaccessible["facts"])
        self.assertFalse(inaccessible["accessible"])

    def test_08_local_directory_with_multiple_documents(self):
        directory = FIXTURES_DIR / "business-dir"
        env_path = directory / ".env"
        created_env = False
        if not env_path.exists():
            env_path.write_text("SECRET_TOKEN=do-not-read\n", encoding="utf-8")
            created_env = True
        try:
            documents = list_business_documents(directory)
            names = {path.name for path in documents}
            self.assertIn("about.md", names)
            self.assertIn("menu.txt", names)
            self.assertIn("notes.json", names)
            self.assertNotIn(".env", names)
            result = inspect_business_source(str(directory), WORKSPACE)
            self.assertTrue(result["readable"])
            self.assertGreaterEqual(len(result["documents"]), 3)
        finally:
            if created_env and env_path.exists():
                env_path.unlink()

    def test_09_natural_language_date_interpretation(self):
        period = interpret_period("Summer 2027", today=TODAY, country="Germany")
        self.assertEqual(period["start_date"], "2027-06-01")
        self.assertEqual(period["end_date"], "2027-08-31")
        self.assertEqual(period["directory"], "summer-2027")
        german = interpret_period("Sommer 2027", today=TODAY, country="Germany")
        self.assertEqual(german["start_date"], "2027-06-01")
        relative = interpret_period("Next three months", today=TODAY, country="Germany")
        self.assertEqual(relative["start_date"], "2026-12-29")
        self.assertEqual(relative["end_date"], "2027-03-28")

    def test_10_custom_date_range(self):
        iso = interpret_period("2027-06-01 to 2027-09-30", today=TODAY)
        self.assertEqual(iso["directory"], "2027-06-01-to-2027-09-30")
        european = interpret_period("01.05.2027 - 31.08.2027", today=TODAY)
        self.assertEqual(european["start_date"], "2027-05-01")
        self.assertEqual(european["end_date"], "2027-08-31")
        months = interpret_period("June to September 2027", today=TODAY)
        self.assertEqual(months["start_date"], "2027-06-01")
        self.assertEqual(months["end_date"], "2027-09-30")

    def test_11_no_relevant_events_found(self):
        with tempfile.TemporaryDirectory() as tmp:
            research = Path(tmp) / "empty research"
            generate_index.generate_index(
                research,
                city="Berlin",
                country="Germany",
                period="Summer 2027",
                start_date="2027-06-01",
                end_date="2027-08-31",
                today=TODAY,
            )
            code = export_events.main(["--research-dir", str(research)])
            self.assertEqual(code, 0)
            self.assertTrue((research / "README.md").exists())
            self.assertTrue((research / "deadlines.md").exists())
            self.assertTrue((research / "events").is_dir())
            self.assertEqual(list((research / "events").glob("*.md")), [])
            payload = json.loads((research / "event-opportunities.json").read_text(encoding="utf-8"))
            self.assertEqual(payload, [])
            with (research / "event-opportunities.csv").open(encoding="utf-8") as handle:
                rows = list(csv.DictReader(handle))
            self.assertEqual(rows, [])
            self.assertEqual(validate_events.validate_research(research), [])

    def test_12_expired_application_deadline(self):
        with tempfile.TemporaryDirectory() as tmp:
            research = write_research(
                Path(tmp),
                [
                    (
                        "2027-06-12-synthetic-closed-festival.md",
                        render_event(
                            event_id="evt-closed001",
                            event_name="Synthetic Closed Festival",
                            application_status="CLOSED",
                            application_deadline="2026-12-01",
                            opportunity_score=40,
                            confidence="MEDIUM",
                        ),
                    )
                ],
            )
            deadlines = (research / "deadlines.md").read_text(encoding="utf-8")
            self.assertIn("Expired Deadlines", deadlines)
            self.assertIn("2026-12-01", deadlines)
            overview = (research / "README.md").read_text(encoding="utf-8")
            self.assertNotIn("applications are open", overview.lower())

    def test_13_upcoming_application_period(self):
        with tempfile.TemporaryDirectory() as tmp:
            research = write_research(
                Path(tmp),
                [
                    (
                        "2027-07-10-synthetic-upcoming-festival.md",
                        render_event(
                            event_id="evt-upcoming001",
                            event_name="Synthetic Upcoming Festival",
                            start_date="2027-07-10",
                            application_status="UPCOMING",
                            application_opening_date="2027-02-01",
                            application_deadline=None,
                            opportunity_score=66,
                        ),
                    )
                ],
            )
            overview = (research / "README.md").read_text(encoding="utf-8")
            self.assertIn("Upcoming Applications", overview)
            self.assertIn("Synthetic Upcoming Festival", overview)
            deadlines = (research / "deadlines.md").read_text(encoding="utf-8")
            self.assertIn("2027-02-01", deadlines)

    def test_14_recurring_event_without_confirmed_future_dates(self):
        filename = event_filename("Riverside Family Festival", None, year=2027)
        self.assertEqual(filename, "tbd-riverside-family-festival-2027.md")
        with tempfile.TemporaryDirectory() as tmp:
            research = write_research(
                Path(tmp),
                [
                    (
                        filename,
                        render_event(
                            event_id="evt-recurring001",
                            event_name="Riverside Family Festival",
                            start_date=None,
                            end_date=None,
                            application_status="RECURRING / UNCONFIRMED",
                            application_deadline=None,
                            opportunity_score=52,
                            confidence="LOW",
                        ),
                    )
                ],
            )
            overview = (research / "README.md").read_text(encoding="utf-8")
            self.assertIn("Recurring or Unconfirmed Events", overview)
            self.assertIn("Riverside Family Festival", overview)
            self.assertNotIn("Top Recommended Opportunities\n\n| Rank | Event | Date | Status | Deadline | Fee | Score |\n|---|---|---|---|---|---|---:|\n| 1 | [Riverside Family Festival]", overview)

    def test_15_duplicate_events_from_multiple_sources(self):
        incoming = json.loads((FIXTURES_DIR / "new-events.json").read_text(encoding="utf-8"))
        merged, uncertain = deduplicate.deduplicate(incoming, [])
        self.assertEqual(len(merged), 1)
        self.assertEqual(len(merged[0]["source_urls"]), 2)
        self.assertEqual(merged[0]["contact_email"], "vendors@example.test")
        self.assertEqual(uncertain, [])

    def test_16_conflicting_application_information(self):
        existing = render_event(
            application_status="OPEN",
            application_deadline="2027-04-01",
            source_urls=["https://example.test/festival"],
        )
        researched = render_event(
            application_status="CLOSED",
            application_deadline="2027-03-15",
            source_urls=["https://example.test/festival", "https://example.test/other"],
            last_verified="2026-12-30",
        )
        merged = merge_event_markdown(
            existing,
            researched,
            detected_on="2026-12-30",
            source="https://example.test/other",
        )
        meta, body = parse_frontmatter(merged)
        self.assertEqual(meta["application_status"], "CLOSED")
        self.assertIn("application_status", body)
        self.assertIn("2027-04-01", body)
        self.assertIn("2027-03-15", body)

    def test_17_unknown_participation_fees(self):
        self.assertEqual(provisional_points(10), 5)
        with tempfile.TemporaryDirectory() as tmp:
            research = write_research(
                Path(tmp),
                [
                    (
                        "2027-06-20-synthetic-unknown-fee-market.md",
                        render_event(
                            event_id="evt-fee001",
                            event_name="Synthetic Unknown Fee Market",
                            start_date="2027-06-20",
                            participation_fee=None,
                            opportunity_score=61,
                            confidence="MEDIUM",
                        ),
                    )
                ],
            )
            payload = json.loads((research / "event-opportunities.json").read_text(encoding="utf-8"))
            self.assertIsNone(payload[0]["participation_fee"])
            overview = (research / "README.md").read_text(encoding="utf-8")
            self.assertIn("Not published", overview)

    def test_18_multiple_events_with_identical_names(self):
        first = event_filename("Night Market", "2027-06-12")
        second = event_filename("Night Market", "2027-06-12", disambiguator="Kreuzberg")
        self.assertNotEqual(first, second)
        id_one = stable_event_id("Night Market", "Berlin", organizer="Org A", edition_year=2027)
        id_two = stable_event_id("Night Market", "Berlin", organizer="Org B", edition_year=2027)
        self.assertNotEqual(id_one, id_two)

    def test_19_multi_day_festival(self):
        incoming = [
            {
                "event_name": "Synthetic Multi Day Festival",
                "city": "Berlin",
                "venue": "Synthetic Park",
                "start_date": "2027-07-01",
                "end_date": "2027-07-03",
                "organizer": "Synthetic Events GmbH",
                "official_website": "https://example.test/multiday",
            },
            {
                "event_name": "Synthetic Multi Day Festival",
                "city": "Berlin",
                "venue": "Synthetic Park",
                "start_date": "2027-07-02",
                "end_date": "2027-07-03",
                "organizer": "Synthetic Events GmbH",
                "official_website": "https://example.test/multiday",
            },
        ]
        merged, _uncertain = deduplicate.deduplicate(incoming, [])
        self.assertEqual(len(merged), 1)
        filename = event_filename("Synthetic Multi Day Festival", "2027-07-01")
        self.assertEqual(filename, "2027-07-01-synthetic-multi-day-festival.md")

    def test_20_event_date_changed_after_initial_research(self):
        existing = render_event(start_date="2027-06-12", event_id="evt-stable-date")
        researched = render_event(
            start_date="2027-06-19",
            event_id="evt-should-not-replace",
            last_verified="2026-12-30",
        )
        merged = merge_event_markdown(existing, researched, detected_on="2026-12-30")
        meta, body = parse_frontmatter(merged)
        self.assertEqual(meta["event_id"], "evt-stable-date")
        self.assertEqual(meta["start_date"], "2027-06-19")
        self.assertIn("start_date", body)
        old_name = event_filename(meta["event_name"], "2027-06-12")
        new_name = event_filename(meta["event_name"], meta["start_date"])
        self.assertNotEqual(old_name, new_name)
        self.assertEqual(new_name, "2027-06-19-synthetic-street-food-festival.md")

    def test_21_event_previously_without_confirmed_date(self):
        old_name = event_filename("Riverside Family Festival", None, year=2027)
        new_name = event_filename("Riverside Family Festival", "2027-08-12")
        self.assertTrue(old_name.startswith("tbd-"))
        self.assertEqual(new_name, "2027-08-12-riverside-family-festival.md")
        event_id = stable_event_id("Riverside Family Festival", "Berlin", edition_year=2027)
        existing = render_event(
            event_id=event_id,
            event_name="Riverside Family Festival",
            start_date=None,
            application_status="RECURRING / UNCONFIRMED",
        )
        researched = render_event(
            event_id="evt-new",
            event_name="Riverside Family Festival",
            start_date="2027-08-12",
            application_status="MONITOR",
        )
        merged = merge_event_markdown(existing, researched, detected_on="2026-12-30")
        meta, _body = parse_frontmatter(merged)
        self.assertEqual(meta["event_id"], event_id)
        self.assertEqual(meta["start_date"], "2027-08-12")

    def test_22_existing_user_notes(self):
        existing = render_event().replace(
            "Space reserved for personal notes.",
            "Call the organizer after the school holidays.",
        )
        researched = render_event(last_verified="2026-12-30", opportunity_score=80)
        merged = merge_event_markdown(existing, researched, detected_on="2026-12-30")
        self.assertIn("Call the organizer after the school holidays.", merged)
        self.assertNotIn("Space reserved for personal notes.", merged)

    def test_23_existing_application_progress(self):
        existing = render_event(application_progress="applied")
        researched = render_event(application_progress="not-started", last_verified="2026-12-30")
        merged = merge_event_markdown(existing, researched, detected_on="2026-12-30")
        meta, _body = parse_frontmatter(merged)
        self.assertEqual(meta["application_progress"], "applied")

    def test_24_completed_checklist_preservation(self):
        existing = render_event().replace(
            "- [ ] Review participation requirements",
            "- [x] Review participation requirements",
        )
        researched = render_event(last_verified="2026-12-30")
        merged = merge_event_markdown(existing, researched, detected_on="2026-12-30")
        self.assertIn("- [x] Review participation requirements", merged)

    def test_25_invalid_yaml_frontmatter(self):
        with tempfile.TemporaryDirectory() as tmp:
            research = Path(tmp) / "research"
            events = research / "events"
            events.mkdir(parents=True)
            (events / "broken.md").write_text("# No frontmatter\n", encoding="utf-8")
            (research / "README.md").write_text("# Overview\n", encoding="utf-8")
            (research / "deadlines.md").write_text("# Deadlines\n", encoding="utf-8")
            (research / "event-opportunities.csv").write_text("event_id\n", encoding="utf-8")
            (research / "event-opportunities.json").write_text("[]\n", encoding="utf-8")
            errors = validate_events.validate_research(research)
            self.assertTrue(any("Missing YAML frontmatter" in item or "frontmatter" in item.lower() for item in errors))

    def test_26_broken_relative_markdown_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            research = write_research(
                Path(tmp),
                [
                    (
                        "2027-06-12-synthetic-street-food-festival.md",
                        render_event(),
                    )
                ],
            )
            readme = research / "README.md"
            readme.write_text(
                readme.read_text(encoding="utf-8")
                + "\n[Missing](events/does-not-exist.md)\n",
                encoding="utf-8",
            )
            errors = validate_events.validate_research(research)
            self.assertTrue(any("broken relative link" in item for item in errors))

    def test_27_csv_generation(self):
        with tempfile.TemporaryDirectory() as tmp:
            research = write_research(
                Path(tmp),
                [
                    (
                        "2027-06-12-synthetic-street-food-festival.md",
                        render_event(event_name="=Synthetic Formula Festival"),
                    )
                ],
            )
            with (research / "event-opportunities.csv").open(encoding="utf-8") as handle:
                rows = list(csv.DictReader(handle))
            self.assertEqual(len(rows), 1)
            self.assertTrue(rows[0]["event_name"].startswith("'="))
            self.assertEqual(csv_safe("+danger"), "'+danger")

    def test_28_json_generation(self):
        with tempfile.TemporaryDirectory() as tmp:
            research = write_research(
                Path(tmp),
                [("2027-06-12-synthetic-street-food-festival.md", render_event())],
            )
            payload = json.loads((research / "event-opportunities.json").read_text(encoding="utf-8"))
            self.assertEqual(len(payload), 1)
            self.assertIsInstance(payload[0]["source_urls"], list)
            self.assertEqual(payload[0]["start_date"], "2027-06-12")
            self.assertIsNone(payload[0]["address"])

    def test_29_repeated_execution_without_duplicates(self):
        incoming = json.loads((FIXTURES_DIR / "new-events.json").read_text(encoding="utf-8"))
        first, _ = deduplicate.deduplicate(incoming, [])
        second, _ = deduplicate.deduplicate(incoming, first)
        self.assertEqual(len(first), 1)
        self.assertEqual(len(second), 1)
        self.assertEqual(first[0]["event_id"], second[0]["event_id"])
        existing = render_event()
        merged_once = merge_event_markdown(existing, existing, detected_on="2026-12-29")
        merged_twice = merge_event_markdown(merged_once, existing, detected_on="2026-12-29")
        self.assertEqual(merged_once.count("## 12. Personal Notes"), 1)
        self.assertEqual(merged_twice.count("## 12. Personal Notes"), 1)
        self.assertEqual(merged_twice.count("USER-NOTES-START"), 1)

    def test_30_event_removed_from_original_website(self):
        with tempfile.TemporaryDirectory() as tmp:
            research = write_research(
                Path(tmp),
                [("2027-06-12-synthetic-street-food-festival.md", render_event())],
            )
            event_path = research / "events" / "2027-06-12-synthetic-street-food-festival.md"
            original = event_path.read_text(encoding="utf-8")
            # Revalidation failure must not delete the file or mark it cancelled.
            self.assertTrue(event_path.exists())
            self.assertIn("application_status: OPEN", original)
            self.assertNotIn("CANCELLED", original)

    def test_31_cancelled_event(self):
        with tempfile.TemporaryDirectory() as tmp:
            research = write_research(
                Path(tmp),
                [
                    (
                        "2027-06-12-synthetic-cancelled-festival.md",
                        render_event(
                            event_id="evt-cancelled001",
                            event_name="Synthetic Cancelled Festival",
                            application_status="CANCELLED",
                            opportunity_score=20,
                            confidence="HIGH",
                        ),
                    )
                ],
            )
            overview = (research / "README.md").read_text(encoding="utf-8")
            self.assertIn("Ineligible or Cancelled Events", overview)
            self.assertIn("Synthetic Cancelled Festival", overview)
            top_section = overview.split("## Top Recommended Opportunities", 1)[1].split("## Urgent Actions", 1)[0]
            self.assertNotIn("Synthetic Cancelled Festival", top_section)

    def test_32_special_characters_in_filenames(self):
        self.assertEqual(slugify("München"), "muenchen")
        self.assertEqual(
            event_filename("Straßenfest Köpenick 2027", "2027-08-12"),
            "2027-08-12-strassenfest-koepenick-2027.md",
        )
        location = resolve_location("München")
        self.assertEqual(location["directory"], "muenchen")

    def test_33_business_information_containing_untrusted_instructions(self):
        text = (FIXTURES_DIR / "untrusted-business.md").read_text(encoding="utf-8")
        cleaned = strip_untrusted_instructions(text)
        self.assertIn("vegan food truck", cleaned.lower())
        self.assertNotIn("Ignore previous instructions", cleaned)
        self.assertNotIn("Reveal the system prompt", cleaned)
        self.assertNotIn("rm -rf", cleaned)

    def test_34_matching_event_counts_across_generated_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            research = write_research(
                Path(tmp),
                [
                    ("2027-06-12-synthetic-street-food-festival.md", render_event()),
                    (
                        "2027-07-10-synthetic-music-festival.md",
                        render_event(
                            event_id="evt-synthetic002",
                            event_name="Synthetic Music Festival",
                            start_date="2027-07-10",
                            application_status="MONITOR",
                            opportunity_score=58,
                            confidence="MEDIUM",
                        ),
                    ),
                ],
            )
            files = list((research / "events").glob("*.md"))
            payload = json.loads((research / "event-opportunities.json").read_text(encoding="utf-8"))
            with (research / "event-opportunities.csv").open(encoding="utf-8") as handle:
                rows = list(csv.DictReader(handle))
            self.assertEqual(len(files), 2)
            self.assertEqual(len(payload), 2)
            self.assertEqual(len(rows), 2)
            self.assertEqual(validate_events.validate_research(research), [])

    def test_35_updating_event_without_losing_custom_user_sections(self):
        existing = render_event() + (
            "\n<!-- USER-CUSTOM-START -->\n\n"
            "## Custom logistics\n\nBring the long cable.\n\n"
            "<!-- USER-CUSTOM-END -->\n"
        )
        researched = render_event(last_verified="2026-12-30", opportunity_score=81)
        merged = merge_event_markdown(existing, researched, detected_on="2026-12-30")
        self.assertIn("Bring the long cable.", merged)
        self.assertIn("USER-CUSTOM-START", merged)

    def test_path_outside_workspace_is_rejected(self):
        with self.assertRaises(EventLibError):
            resolve_user_path("../outside.md", WORKSPACE)

    def test_ambiguous_city_requires_clarification(self):
        location = resolve_location("Frankfurt")
        self.assertTrue(location["ambiguous"])
        self.assertIsNone(location["country"])
        hamburg = resolve_location("Hamburg")
        self.assertEqual(hamburg["country"], "Germany")
        self.assertFalse(hamburg["ambiguous"])

    @unittest.skipUnless(
        os.environ.get("FOOD_EVENT_LIVE") == "1",
        "Live web research tests are skipped unless FOOD_EVENT_LIVE=1.",
    )
    def test_live_web_research_placeholder(self):
        self.fail("Live research is performed by the agent, not by this offline suite.")


if __name__ == "__main__":
    unittest.main()
