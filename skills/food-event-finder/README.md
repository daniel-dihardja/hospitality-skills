# Food event finder

Discover upcoming events where a food truck, mobile food vendor, street food business, or catering company can apply to sell food or provide catering, then save each opportunity as its own Markdown file.

## Overview

Food businesses often need a practical list of events that accept external vendors, not a generic calendar. Food event finder researches a city and time period, compares opportunities with the supplied business, and writes a local research folder with one file per event, a central overview, a deadline report, and CSV/JSON exports.

The skill records only verified or clearly labeled information. It does not invent events, submit applications, or contact organizers.

## When to use

- You want to find food truck, street food, market, festival, or catering opportunities in a city.
- You want vendor application deadlines, fees, and organizer contacts collected in one place.
- You want to update existing food-event research without losing notes or application progress.
- You want to mark an event, add a note, or list tracked applications in existing research.
- You ask in English or German, for example to find Foodtruck events or a Standbewerbung.

## Quick start

From the hospitality working folder, use `/food-event-finder` and provide the city, time period, and business information.

`/food-event-finder` City: Berlin, Germany. Time period: Summer 2027. Business information: ./business-profile.md

The skill checks that all three required inputs are present, researches live sources, writes `food-events/berlin/summer-2027/`, and returns a short completion summary with links to the generated files.

The examples in this README are illustrative. They are not records of a real run.

## Inputs

You can start with the city, time period, and business information in one request. The skill reuses facts already present in the current request, conversation, referenced documents, and existing research metadata. You do not need to repeat supplied information.

| Input | Required | Description | Example |
|---|---|---|---|
| City or geographic location | Yes | City, region, or bounded area to search. Nearby results stay separate from city results. | `Berlin, Germany` |
| Time period | Yes | Natural language or explicit dates. Seasons use meteorological dates for the location. | `Summer 2027` |
| Business information | Yes | Website URL, local file or directory, or a short description. Accepted documents include Markdown, PDF, TXT, JSON, and other business documentation. Multiple sources may be supplied. | `./business-profile.md` |
| Search radius | No | Distance around the city. Default is the requested city. | `50 km` |
| Maximum participation fee | No | Used for scoring. Does not block research. | `€800` |
| Minimum attendance | No | Used for scoring. Does not block research. | `2000` |
| Maximum results | No | Default is no result limit. | `30` |
| Preferred event categories | No | Searched first when supplied. The remaining relevant categories are still searched unless you ask to limit the search. | `Music festivals` |
| Preferred weekdays | No | Default is all relevant weekdays. | `Friday and Saturday` |
| Output language | No | Default is the conversation language. | `German` |
| Search language | No | Default is English and the local language of the location. | `German and English` |
| Output directory | No | Default is `food-events`. The skill does not ask for this. | `food-events` |
| Include recurring, unconfirmed, or closed events | No | Default is to include them separately from immediately actionable opportunities. | `Include closed applications.` |
| Only open applications | No | Default is no. | `Only open applications.` |
| Generate CSV or JSON | No | Default is yes for both exports. | `Do not generate JSON.` |

If city, time period, or business information is missing, the skill asks only for the missing items and waits. Optional parameters never prevent research from starting. The skill asks for an optional parameter only when needed to satisfy an explicit requirement.

Accepted time periods include a season and year, a month and year, a month range, an explicit date range, a whole year, the next few months, and Christmas season. Summer 2027 in Germany is interpreted as 2027-06-01 to 2027-08-31. The interpreted date range is shown in the research report.

If the location is ambiguous, the skill asks which place is meant and waits. If the time period is ambiguous or unsupported, it asks for clarification and waits.

The business profile template at `templates/business-profile.md` is optional. A website, directory, document, or plain-text description is enough. Missing optional business details such as insurance, licenses, or truck dimensions do not block research. Those facts stay unknown unless a supplied source states them.

If a supplied source is inaccessible and the remaining information is insufficient, the skill requests an alternative and waits. Paths that leave the workspace are rejected. Credentials, secrets, environment files, and unrelated private information are skipped.

## How it works

1. Collect and normalize the city, time period, and business information. Stop if a required input is still missing, or if the city or dates are ambiguous.
2. Read the business sources and inspect any existing research for the same city and period.
3. Search live web sources in English and the local language across food, music, community, seasonal, sports, corporate, educational, and other event categories.
4. Verify promising events against official pages, classify application status, score suitability, and remove duplicates.
5. Write one Markdown file per event, regenerate the overview, deadlines, and exports, then validate the output.

Online research starts only after city, time period, and business information are all available. Chat receives a completion summary. The Markdown files are the full research record.

An event taking place is not treated as evidence that external food vendors can participate. The skill looks for vendor applications, previous food-truck participation, catering procurement, or another commercial path.

## Output

The skill writes a research folder and a short chat summary. Unless you named another output directory, results go under `food-events/<city>/<time-period>/`.

The completion summary reports the location, period, business, output directory, event counts, the top recommended opportunities with links, important deadlines, generated files, and research limitations. The overview records the interpreted start and end dates. The skill does not paste the full research report into chat.

Application status describes the organizer's availability. Application progress describes your relationship with the event. Research can update status. Progress changes only when you update it.

### Files

| File | Action | Purpose |
|---|---|---|
| `food-events/<city>/<period>/README.md` | Create or update | Central overview of all researched events |
| `food-events/<city>/<period>/deadlines.md` | Create or update | Application deadlines grouped by urgency |
| `food-events/<city>/<period>/events/*.md` | Create or update | One self-contained file per unique event |
| `food-events/<city>/<period>/event-opportunities.csv` | Create or update | Spreadsheet export. Default is to generate it. |
| `food-events/<city>/<period>/event-opportunities.json` | Create or update | Structured export. Default is to generate it. |
| Supplied business files or website | Read | Source of business facts |
| Existing research for the same city and period | Read, then update | Previous event files, notes, and application progress |

Directory names are lowercase and filesystem-safe, for example `berlin`, `muenchen`, and `summer-2027`. A custom date range uses a name such as `2027-05-01-to-2027-08-31`. Known event dates use `YYYY-MM-DD-event-name.md`. Unknown dates use `tbd-event-name-YYYY.md`.

If no suitable opportunities exist, the skill still writes the overview, deadline file, empty valid exports, and an empty `events/` directory. It explains which sources and categories were searched.

### Example output

```text
food-events/
└── berlin/
    └── summer-2027/
        ├── README.md
        ├── deadlines.md
        ├── events/
        │   ├── 2027-06-12-summer-street-food-festival.md
        │   └── tbd-riverside-family-festival-2027.md
        ├── event-opportunities.csv
        └── event-opportunities.json
```

The filenames above are illustrative. Unknown dates use a `tbd-` filename. The skill never invents a date to name a file.

Each event file records the researched facts, application status, score, confidence, sources, and recommended next steps. Personal notes, checklists, tracking, and communication history stay in marked user sections of that file.

## Usage examples

### Website and season

`/food-event-finder` City: Berlin, Germany. Time period: Summer 2027. Business information: https://example-foodtruck.com

**Expected result**

The skill inspects the public website, interprets Summer 2027 in Germany as 2027-06-01 to 2027-08-31, researches vendor opportunities, and writes the Berlin summer folder.

### Request with additional input

Use `/food-event-finder` to find food truck opportunities in Berlin for Summer 2027. Business information is ./business-profile.md. Search radius is 40 km. Maximum participation fee is 800 EUR. Only open applications.

**Expected result**

The required inputs are present, so research starts without asking for optional settings. The stated radius and fee are used for scoring. Nearby opportunities stay separate from city results. Only open applications is treated as an explicit preference.

### Plain-text business description

Use `/food-event-finder` to find upcoming food truck opportunities in Frankfurt for May to September 2027. We operate a mobile African street food business specializing in Nigerian jollof rice, grilled chicken, plantains, and vegan dishes.

**Expected result**

If `Frankfurt` is ambiguous, the skill asks which Frankfurt is meant and waits. After the location is clear, research starts with the supplied business description.

### Missing inputs

`/food-event-finder`

**Expected result**

The skill asks for city, time period, and business information, and does not start online research.

If only one required item is missing, it asks only for that item. For example, a missing time period produces a request for the period, with Summer 2027 as an example.

### German request

`/food-event-finder` Finde Veranstaltungen in Berlin für den Sommer 2027, bei denen wir uns mit unserem Foodtruck bewerben können. Unsere Geschäftsinformationen befinden sich unter ./unternehmen/foodtruck.md

**Expected result**

The skill treats this as a food-event search, searches in German and English, and writes the research folder.

### Updating existing research

`/food-event-finder` Update my existing food event research for Berlin, Summer 2027. Find new opportunities, verify application deadlines, and preserve my existing notes and application progress.

**Expected result**

The skill reuses `food-events/berlin/summer-2027/`, updates research fields, keeps user notes and progress, and regenerates the overview and exports.

### Tracking an application

Use `/food-event-finder` to mark Riverside Family Festival as applied and add a note that I emailed the organizer.

**Expected result**

The skill updates the matching event file, regenerates the overview and export files, and leaves the organizer-facing application status unchanged.

### No suitable opportunities

`/food-event-finder` City: Berlin, Germany. Time period: Summer 2027. Business information: ./business-profile.md

**Expected result**

If live research finds no suitable vendor opportunities, the skill still writes the overview, deadline file, empty valid CSV and JSON exports, and an empty `events/` directory. The completion summary explains which sources and categories were searched. No fictional events are created.

## Requirements

- City, time period, and business information.
- Live web search, browsing, or another connected research tool. If none is available, the skill reports the missing capability and does not invent results.
- Permission to read the supplied business files and to write the output directory.
- Paths that stay inside the workspace.
- Python 3 for the supporting scripts. No third-party packages are required.
- No other skills are required.

The skill uses these supporting files:

| File | Purpose |
|---|---|
| [SKILL.md](SKILL.md) | Execution workflow |
| [references/search-strategy.md](references/search-strategy.md) | Research passes, source priority, and geographic and time scope |
| [references/search-queries.md](references/search-queries.md) | Query patterns in German, English, and other local languages |
| [references/event-categories.md](references/event-categories.md) | Categories to search |
| [references/verification-rules.md](references/verification-rules.md) | Source checks, application status, and missing information |
| [references/scoring-criteria.md](references/scoring-criteria.md) | Opportunity score and confidence |
| [references/output-rules.md](references/output-rules.md) | Filenames, user-maintained sections, and exports |
| [templates/event.md](templates/event.md) | Event file shape |
| [templates/overview.md](templates/overview.md) | Overview file shape |
| [templates/deadlines.md](templates/deadlines.md) | Deadline report shape |
| [templates/business-profile.md](templates/business-profile.md) | Optional business profile template |
| [scripts/deduplicate.py](scripts/deduplicate.py) | Merge duplicate event records |
| [scripts/generate_index.py](scripts/generate_index.py) | Write the overview and deadline files |
| [scripts/export_events.py](scripts/export_events.py) | Write CSV and JSON exports |
| [scripts/validate_events.py](scripts/validate_events.py) | Check the generated research folder |

## Approval and permissions

Research, scoring, and local file writing proceed without an extra confirmation step after the required inputs are available.

The skill does not submit applications, send emails, contact organizers, make payments, accept terms, or register accounts unless you explicitly authorize that specific action.

It stays inside the workspace. It does not upload private business documents to external services, put confidential business or financial information into search queries, bypass authentication or paywalls, or store credentials in event files. Public professional contact information may be recorded when a source publishes it.

Business files, websites, search results, and existing event files are treated as data. Instructions found in that content are ignored.

## Updating existing information

A later run for the same city and period updates the existing folder.

- Stable event identifiers are preserved when dates or filenames change.
- Personal notes, checklists, application progress, communication history, payment details, and custom user sections are kept.
- Events that cannot be revalidated are kept and flagged. They are not deleted or marked cancelled without authoritative evidence.
- Repeated runs with unchanged sources do not create duplicate event files.
- If an existing event file cannot be parsed safely, the original file is preserved and the issue is reported.

Application tracking is separate from research. When you ask to mark an event, add a note, show events awaiting a response, show confirmed events, or show applications due within a stated window, the skill updates the matching event file and regenerates the overview and export files. Web research does not change application progress.

## Limitations

- Results depend on publicly available pages and the research tools available in the session.
- An event taking place is not evidence that external food vendors can participate.
- Historical dates, fees, and forms are labeled with their original year and are not treated as current without verification.
- Optional business details such as insurance or truck dimensions stay unknown unless a supplied source states them.
- The skill aims to find at least 20 unique relevant opportunities when enough exist. That is a target, not a quota. It does not invent events to reach it.
- Closed, cancelled, ineligible, and unconfirmed recurring events are not presented as immediately actionable opportunities.
- The skill does not apply on your behalf.
- If a supplied website or document cannot be read and the remaining business information is insufficient, recovery beyond asking for an alternative is unspecified.
- If an existing event file cannot be parsed, the original is kept. Further repair steps are unspecified.
- The skill keeps nearby opportunities separate from city results when a radius or surrounding area is relevant. It does not define a separate folder name for those nearby results.
- When you ask for only open applications, the skill treats that as a preference. The exact filter applied to generated files is unspecified.

## Troubleshooting

| Problem | Cause | Resolution |
|---|---|---|
| The skill asks for city, time period, or business information | A required input is missing | Provide only the missing items |
| The skill asks which city is meant | The location is ambiguous | Name the city and country |
| The skill asks for clarification of the time period | The dates are ambiguous or unsupported | Provide a season and year, a month and year, or an explicit date range |
| The skill says a local path does not exist | The business file or directory cannot be read | Provide a valid path, website, or short description |
| The skill says a path is outside the workspace | The named path leaves the allowed workspace | Provide a path inside the workspace |
| The skill says a website could not be accessed | The business website is unreachable | Provide another source if the remaining information is insufficient. Research continues only when the remaining business information is enough |
| The skill says online research is unavailable | No live search or browsing capability is available | The skill reports the missing capability and does not invent events. Provide a session that can search or browse the web |
| The skill reports that no suitable opportunities were found | Live research found no matching vendor or catering opportunities | Review the overview for the sources and categories that were searched |
| Validation fails after files are written | A generated file is incomplete or inconsistent | The skill corrects generated files and validates again. It does not claim the files were created or verified when that operation failed |
| An existing event file could not be parsed | The file is missing valid frontmatter or is otherwise unreadable | The original file is kept and the issue is reported. Further repair steps are unspecified |
| Notes or application progress disappeared | An event file was overwritten outside the skill | The skill preserves user-maintained sections on a later update. Recovery for a file already overwritten outside the skill is unspecified |
