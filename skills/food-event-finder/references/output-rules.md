# Output rules

Markdown event files are the primary persistent records. CSV and JSON exports are supplementary.

## Directory layout

Default output directory: `food-events/` at the workspace root.

```text
food-events/
└── [city]/
    └── [time-period]/
        ├── README.md
        ├── deadlines.md
        ├── events/
        │   └── [event-date]-[event-name].md
        ├── event-opportunities.csv
        └── event-opportunities.json
```

Use lowercase, filesystem-safe directory names. Examples: `berlin`, `muenchen`, `frankfurt-am-main`, `summer-2027`, `june-2027`, `2027`. Custom ranges use `2027-05-01-to-2027-08-31`.

Keep generated paths inside the intended output directory. Do not ask the user for an output directory. Create missing directories automatically.

## Event files

Write one Markdown file per unique event in `events/`. Do not combine events. Do not deliver results only in chat.

Include open, upcoming, contact-required, monitor, relevant recurring, relevant closed, and previously tracked cancelled or ineligible opportunities.

Filename rules:

- Known start date: `YYYY-MM-DD-event-name.md`
- Unknown date: `tbd-event-name-YYYY.md`
- Lowercase, hyphens for spaces, unsafe characters removed, special characters transliterated, meaningful numbers preserved
- Include the year for recurring events
- Never invent a date to generate a filename
- If two distinct events would share a filename, append the venue or another unique identifier

Follow [../templates/event.md](../templates/event.md). Replace placeholders with researched values.

## User-maintained sections

Preserve these marker blocks exactly during automated updates:

- `USER-CHECKLIST`
- `USER-TRACKING`
- `USER-COMMUNICATION`
- `USER-NOTES`
- `USER-CUSTOM`

Also preserve `application_progress`, personal notes, completed checklist items, contact history, organizer responses, payment information, user-defined metadata, and custom sections.

If an existing file cannot be parsed safely, keep the original file and report the issue.

## Application progress

Supported values: `not-started`, `interested`, `contacted`, `awaiting-response`, `preparing-application`, `applied`, `waitlisted`, `accepted`, `rejected`, `payment-pending`, `paid`, `confirmed`, `completed`, `withdrawn`, `not-interested`.

When the user asks to mark an event, add a note, or list tracked events, update the matching event file and regenerate overview and export files.

## Incremental updates

When research already exists for the same city and period:

1. Read existing event files and stable identifiers.
2. Search for new events and reverify existing ones.
3. Update changed research fields and append Change History rows.
4. Create files only for newly discovered events.
5. Preserve user-maintained data.
6. Rename files when a date becomes known or changes, keeping the same `event_id`.
7. Update relative links, CSV, and JSON.
8. Do not delete an event file because it was not found online.
9. Do not create duplicate events, sections, or unnecessary change-history rows when nothing changed.

## Overview and deadlines

Generate `README.md` from [../templates/overview.md](../templates/overview.md) and `deadlines.md` from [../templates/deadlines.md](../templates/deadlines.md).

Every discovered event must appear in the overview as a relative Markdown link. Sort recommended opportunities by actionability, score, confidence, and deadline urgency.

Deadline report rules:

- Sort deadlines chronologically.
- Calculate remaining days at execution time in the local timezone.
- Preserve published deadline times where available.
- Link every event to its Markdown file.
- Include application links when available.
- Do not invent deadlines.
- Keep historical deadlines separate.
- Display the generation date.

## Exports

CSV: UTF-8, valid escaping, consistent column order, spreadsheet formula-injection protection for values starting with `=`, `+`, `-`, `@`, tab, or carriage return.

JSON: UTF-8, array of event objects, arrays for `source_urls`, `null` for unknown values, ISO 8601 dates.

Required export fields: `event_id`, `event_name`, `event_type`, `category`, `city`, `country`, `venue`, `address`, `start_date`, `end_date`, `application_status`, `application_progress`, `application_opening_date`, `application_deadline`, `participation_fee`, `revenue_commission`, `currency`, `expected_attendance`, `opportunity_score`, `confidence`, `priority`, `organizer`, `official_website`, `application_url`, `contact_email`, `contact_phone`, `first_discovered`, `last_verified`, `next_verification`, `source_urls`, `markdown_file`.

## Scripts

Run from the skill directory or with explicit paths:

```bash
python scripts/deduplicate.py --input new-events.json --existing-dir food-events/city/period/events --output merged-events.json
python scripts/generate_index.py --research-dir food-events/city/period --city CITY --country COUNTRY --period PERIOD --start-date YYYY-MM-DD --end-date YYYY-MM-DD --business-name NAME --cuisine CUISINE
python scripts/export_events.py --research-dir food-events/city/period
python scripts/validate_events.py --research-dir food-events/city/period
```

Scripts accept paths with spaces, avoid destructive deletes, and return a non-zero exit code on failure.

## Count consistency

Number of unique event records = number of event Markdown files = number of CSV event rows = number of JSON event objects.

Exclude overview and deadline files from event counts.
