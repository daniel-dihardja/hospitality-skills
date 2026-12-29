# Food event finder

Discover upcoming events where a food truck, mobile food vendor, street food business, or catering company can apply to sell food or provide catering, then save each opportunity as its own Markdown file.

## Overview

Food businesses often need a practical list of events that accept external vendors, not a generic calendar. Food event finder researches a city and time period, compares opportunities with the supplied business, and writes a local research folder with one file per event, a central overview, a deadline report, and CSV/JSON exports.

The skill records only verified or clearly labeled information. It does not invent events, submit applications, or contact organizers.

## When to use

- You want to find food truck, street food, market, festival, or catering opportunities in a city.
- You want vendor application deadlines, fees, and organizer contacts collected in one place.
- You want to update existing food-event research without losing notes or application progress.
- You ask in English or German, for example to find Foodtruck events or a Standbewerbung.

## Quick start

From the hospitality working folder, use `/food-event-finder` and provide the city, time period, and business information.

`/food-event-finder` City: Berlin, Germany. Time duration: Summer 2027. Business information: ./business-profile.md

The skill checks that all three required inputs are present, researches live sources, writes `food-events/berlin/summer-2027/`, and returns a short completion summary with links to the generated files.

The examples in this README are illustrative. They are not records of a real run.

## Inputs

| Input | Required | Description | Example |
|---|---|---|---|
| City or geographic location | Yes | City, region, or bounded area to search. Nearby results stay separate from city results. | `Berlin, Germany` |
| Time period | Yes | Natural language or explicit dates. Seasons use meteorological dates for the location. | `Summer 2027` |
| Business information | Yes | Website URL, local file or directory, or a short description. Multiple sources may be supplied. | `./business-profile.md` |
| Search radius | No | Distance around the city. Default is the requested city. | `50 km` |
| Maximum participation fee | No | Used for scoring. Does not block research. | `€800` |
| Minimum attendance | No | Used for scoring. Does not block research. | `2000` |
| Preferred event categories | No | Searched first when supplied. | `Music festivals` |
| Output directory | No | Default is `food-events`. The skill does not ask for this. | `food-events` |
| Output language | No | Default is the conversation language. | `German` |

If city, time period, or business information is missing, the skill asks only for the missing items and waits. Optional parameters never prevent research from starting.

The business profile template at `templates/business-profile.md` is optional. A website, directory, document, or plain-text description is enough.

## How it works

1. Collect and normalize the city, time period, and business information. Stop if a required input is still missing.
2. Read the business sources and inspect any existing research for the same city and period.
3. Search live web sources in English and the local language across food, music, community, seasonal, sports, corporate, educational, and other event categories.
4. Verify promising events against official pages, classify application status, score suitability, and remove duplicates.
5. Write one Markdown file per event, regenerate the overview, deadlines, and exports, then validate the output.

## Output

The skill writes a research folder and a short chat summary. The Markdown files are the primary result.

### Files

| File | Action | Purpose |
|---|---|---|
| `food-events/<city>/<period>/README.md` | Create or update | Central overview of all researched events |
| `food-events/<city>/<period>/deadlines.md` | Create or update | Application deadlines grouped by urgency |
| `food-events/<city>/<period>/events/*.md` | Create or update | One self-contained file per unique event |
| `food-events/<city>/<period>/event-opportunities.csv` | Create or update | Spreadsheet export |
| `food-events/<city>/<period>/event-opportunities.json` | Create or update | Structured export |
| Supplied business files or website | Read | Source of business facts |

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

## Usage examples

### Website and season

`/food-event-finder` City: Berlin, Germany. Time duration: Summer 2027. Business information: https://example-foodtruck.com

**Expected result**

The skill inspects the public website, interprets Summer 2027 in Germany as 2027-06-01 to 2027-08-31, researches vendor opportunities, and writes the Berlin summer folder.

### Plain-text business description

Use `/food-event-finder` to find upcoming food truck opportunities in Frankfurt for May to September 2027. We operate a mobile African street food business specializing in Nigerian jollof rice, grilled chicken, plantains, and vegan dishes.

**Expected result**

If `Frankfurt` is ambiguous, the skill asks which Frankfurt is meant and waits. After the location is clear, research starts with the supplied business description.

### Missing inputs

`/food-event-finder`

**Expected result**

The skill asks for city, time period, and business information, and does not start online research.

### German request

Finde Veranstaltungen in Berlin für den Sommer 2027, bei denen wir uns mit unserem Foodtruck bewerben können. Unsere Geschäftsinformationen befinden sich unter ./unternehmen/foodtruck.md

**Expected result**

The skill treats this as a food-event search, searches in German and English, and writes the research folder.

### Updating existing research

Update my existing food event research for Berlin, Summer 2027. Find new opportunities, verify application deadlines, and preserve my existing notes and application progress.

**Expected result**

The skill reuses `food-events/berlin/summer-2027/`, updates research fields, keeps user notes and progress, and regenerates the overview and exports.

## Requirements

- City, time period, and business information.
- Live web search, browsing, or another connected research tool. If none is available, the skill reports the missing capability and does not invent results.
- Permission to read the supplied business files and to write the output directory.
- Python 3 for the supporting scripts. No third-party packages are required.

## Approval and permissions

Research, scoring, and local file writing proceed without an extra confirmation step after the required inputs are available.

The skill does not submit applications, send emails, contact organizers, make payments, accept terms, or register accounts unless you explicitly authorize that specific action.

## Updating existing information

A later run for the same city and period updates the existing folder.

- Stable event identifiers are preserved when dates or filenames change.
- Personal notes, checklists, application progress, communication history, payment details, and custom user sections are kept.
- Events that cannot be revalidated are kept and flagged. They are not deleted or marked cancelled without authoritative evidence.
- Repeated runs with unchanged sources do not create duplicate event files.

## Limitations

- Results depend on publicly available pages and the research tools available in the session.
- An event taking place is not evidence that external food vendors can participate.
- Historical dates, fees, and forms are labeled with their original year and are not treated as current without verification.
- Optional business details such as insurance or truck dimensions stay unknown unless a supplied source states them.
- The skill does not apply on your behalf.

## Troubleshooting

| Problem | Cause | Resolution |
|---|---|---|
| The skill asks for city, time period, or business information | A required input is missing | Provide only the missing items |
| The skill asks which city is meant | The location is ambiguous | Name the city and country |
| The skill says a local path does not exist | The business file or directory cannot be read | Provide a valid path, website, or short description |
| The skill says online research is unavailable | No live search or browsing capability is available | Enable a research tool or provide sources yourself |
| Validation reports a broken link or count mismatch | A generated file is incomplete or inconsistent | Re-run the index, export, and validation scripts, then correct the files |
| Notes or application progress disappeared | An event file was overwritten outside the skill | Restore the file from your own copy and re-run the update so user sections are preserved |
