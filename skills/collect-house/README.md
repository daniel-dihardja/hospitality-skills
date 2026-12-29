# Collect house

Collect or update one restaurant house profile and store it in `house/house.md`. The profile records identity, location, contact details, opening hours, and other stated house facts.

## Overview

Hospitality work often needs one page of restaurant facts: who the house is, where it is, how to reach it, and when it is open. Collect house gathers those facts from your message, an existing house page, and a restaurant website when one is known. It then writes the house page and reports the result.

The result is one Markdown house page. Blank fields stay blank and are listed as missing. The skill does not invent restaurant facts.

## When to use

- You want to create a house profile for a restaurant or location.
- You want to refresh facts already stored in `house/house.md`.
- You want to correct a house fact, such as hours, address, or contact details.
- You have a website URL, a restaurant name, a city, or a street address and want those facts recorded in one place.

## Quick start

From the hospitality working folder, use `/collect-house` to collect the house profile and give it a website URL.

Use `/collect-house` to collect the house profile from https://harbor-and-rye.example.

The skill looks for an existing `house/house.md`, reads the website, writes `house/house.md`, and reports the path, what changed, and any fields that are still missing.

The examples in this README are illustrative. They are not records of a real run.

## Inputs

You can start with any identifying fact. The skill reuses information already present in your message, an existing house page, or a website URL recorded in either place. You do not need to repeat facts that are already available.

| Input | Required | Description | Example |
|---|---|---|---|
| Start folder path | No | Folder where the house page should live. If omitted, the current working directory is used. A path is read relative to that directory. `/inventory` is treated as `./inventory`. | `HarborAndRye` |
| Website URL | No | Restaurant website to inspect. Also used when the existing house page already records one. | `https://harbor-and-rye.example` |
| Restaurant or location name | No | Name of the restaurant or branch. Part of essential identification when no website URL is available. | `Harbor and Rye` |
| City | No | City of the location. Used with a restaurant name when no website URL is available. | `Lisbon` |
| Full street address | No | Street address of the location. With a restaurant name, this is enough to start without first asking for the city. If the city is still missing after collection, the skill asks for it. | `Rua da Prata 12, 1100-420 Lisbon` |
| Other house facts | No | Facts you already know, such as hours, phone number, or a correction. Latest explicit corrections take priority. | `Opening hours are Tuesday to Saturday, 18:00 to 23:00.` |
| External web search | No | A broader search happens only when you explicitly authorize it. The skill does not define how search results are merged with other sources. | `You may search the web for the restaurant.` |

Essential identification is a restaurant or location name plus a city or a full street address.

If a website URL is available, collection starts without asking you to repeat the name or city. If only a restaurant name is available and neither a city nor a full street address is available, the skill asks for the city and waits. If the existing page already has essential identification, the skill continues and reuses that page. If no usable identifying information exists, it asks for the website URL, or for the restaurant name and city, and waits.

Optional fields do not block the run. Missing optional information is written as blank and listed under `## Missing`.

If a path uses `..` to leave the current working directory, is an absolute path outside it, or is a symbolic link that resolves outside it, the skill stops and says the path is outside the allowed directory.

## How it works

1. Resolve the start folder and the target file. The usual target is `<start-folder>/house/house.md`. If the start folder is already named `house`, the target is `<start-folder>/house.md`.
2. Look for an existing house page. If that file exists and cannot be read, the skill stops and does not overwrite it. If a `house` directory is required and `house` already exists as a file, the skill stops and reports that.
3. If a house page exists, read its field values, `## Notes`, `## Missing`, and `## Sources`.
4. Evaluate the identifying facts already available. If the current input or collected identity names a different restaurant or location from the existing page, the skill asks whether to update that page or keep it, and waits.
5. Ask for essential missing identification when the input rules require it, then wait for your answer.
6. Collect facts from your message, the existing page, and the website URL when one is known. A website fetch uses the homepage and, when they exist, About, Contact, Locations, Opening hours, Menu, Catering, Events, FAQ, and Legal notice or imprint pages on that same site. If the site lists more than one location, use the location you identified, or else the location named on the existing page, when that identification matches one location. Ask you to choose only when more than one location still matches.
7. If the restaurant or location name or the city is still missing after collection, ask for that identification and wait.
8. Resolve conflicts. Keep user-confirmed facts when the website disagrees. If two sources of equal authority disagree, show both values, ask you to choose, and wait.
9. Prepare the complete house page, create `house` if needed, write the Markdown, read the file back, and report the result.

## Output

The skill produces one house profile page. After a successful save, it tells you the path that was written, what changed, which fields are still missing, and any website value that disagreed with a user-confirmed fact. It also shows the saved Markdown.

If the merged page matches the existing file, the skill reports that the house profile is already up to date. It does not rewrite the file only to change `Collected on`.

### Files

| File | Action | Purpose |
|---|---|---|
| `<start-folder>/house/house.md` | Read, create, or update | Usual house profile. |
| `<start-folder>/house.md` | Read, create, or update | Target when the start folder is already named `house`. The skill does not create `house/house/house.md`. |
| `<start-folder>/house/` | Create when needed | Directory for the usual house page. Created only when the target is `<start-folder>/house/house.md` and `house` does not yet exist. |
| Restaurant website pages | Read when a URL is available | Source of stated house facts. The skill follows internal links on that same site only. |

The skill reads an existing house page before writing an update. It does not create another house file or directory on a later run.

### Example output

```markdown
# House

- Location name: Harbor and Rye
- Concept: Neighborhood bakery and evening bistro
- Cuisine: Bakery and seasonal small plates
- Address: Rua da Prata 12, 1100-420
- City: Lisbon
- Service area:
- Opening hours: Tuesday to Saturday, 18:00 to 23:00
- Contact: +351 21 000 0000, hello@harbor-and-rye.example
- Website: https://harbor-and-rye.example
- Catering or events:
- Dietary or offer notes: Vegetarian plates listed on the menu
- Collected on: 2026-12-29

## Notes

## Missing

- Service area
- Catering or events

## Sources

- Website: https://harbor-and-rye.example
- Collected on: 2026-12-29
```

Unknown field values stay blank. The skill does not write `N/A`, `unknown`, or `TBD` in a field. Every blank field is listed under `## Missing` with the exact field name from the template. When every field has a value, `## Missing` is `None`. A fact that a source states as unavailable, such as a confirmed statement that catering is not offered, is recorded as a negative fact and is not listed as missing.

Fields are filled only from permitted sources:

- Location name: official name of the selected restaurant or branch.
- Concept: short description, using the source's own wording when available.
- Cuisine: cuisine or food category stated by a permitted source.
- Address: physical street address, including postal code when available.
- City: city of the selected location.
- Service area: geographic coverage stated for services.
- Opening hours: stated operating hours, including stated exceptions.
- Contact: public business phone number and email address.
- Website: website URL used for this profile.
- Catering or events: stated catering, external-event selling, on-site private events, delivery, food trucks or mobile service, geographic restrictions, and availability or event dates.
- Dietary or offer notes: stated dietary options or distinctive offerings.
- Collected on: collection date in `YYYY-MM-DD`.

The same fact is not copied across fields. A city belongs in City. A street address belongs in Address.

`## Sources` records each website URL actually used, each field you supplied or corrected, and the collection date, with one line per source type. Writing the page does not turn a website-derived field into a user-confirmed field.

Existing `## Notes` text is kept. The skill does not invent notes, and it does not copy a full menu onto the house page.

## Usage examples

### Basic request with a website

`/collect-house` Collect the house profile from https://harbor-and-rye.example.

**Expected result**

The skill inspects the website, prepares a complete house page, creates `house/house.md` if needed, writes the content, verifies the saved text, and reports the path, what changed, and remaining missing fields.

### Request with a name and city

Use `/collect-house` to create a house profile for Harbor and Rye in Lisbon. The phone number is +351 21 000 0000.

**Expected result**

The skill treats the name, city, and phone number as available facts. With no website URL, it collects from your message and any existing page only. It writes the house page. The phone number you supplied is recorded as user-confirmed.

### Incomplete information

`/collect-house` Collect the house information for Harbor and Rye.

**Expected result**

Only a restaurant name is available, and neither a city nor a full street address is available, so the skill asks for the city and waits. After you provide the city, collection continues. Optional missing fields can remain blank. The skill writes the incomplete profile and lists those fields under `## Missing`.

### No identifying information

Use `/collect-house` to collect the house profile.

**Expected result**

The skill asks for the website URL, or for the restaurant name and city, and waits for your answer.

### Updating existing information

`/collect-house` The opening hours changed. Harbor and Rye is now open Wednesday to Sunday, 17:30 to 22:30.

**Expected result**

The skill reads the existing house page, treats your correction as the latest explicit user correction, and overwrites the page with the updated hours. `## Notes` is preserved. A `## Missing` entry is removed when that field now has a value.

### Multiple locations on one website

`/collect-house` Collect the house profile from https://harbor-group.example for the Lisbon branch.

**Expected result**

If the site lists more than one location, the skill uses the location you identified when that identification matches one location. If you did not identify a location, it reuses the location named on the existing house page when that name matches one location. It collects facts for the selected location only and does not copy a fact from another location. A brand-wide service claim is used for the selected location only when the site states that it applies there. If more than one location still matches, the skill asks you to choose and waits.

### Website disagrees with a confirmed fact

Use `/collect-house` to refresh the house profile.

**Expected result**

The skill reuses the existing page and its website URL. A previously user-confirmed fact is kept even if the website now shows a different value. The result report names the website value. If the website no longer states a previously collected fact, the existing value is kept.

### Different restaurant from the existing page

`/collect-house` Collect the house profile for Cedar Room in Porto.

**Expected result**

If `house/house.md` already describes a different restaurant or location, the skill asks whether to update that page or keep it, and waits. It does not write a replacement until you answer. Identity is treated as different when the location name differs, or when both pages have a city or address and those values identify a different place.

### Profile already up to date

`/collect-house` Refresh the house profile.

**Expected result**

If the merged page matches the existing file, the skill reports that the house profile is already up to date and leaves the file unchanged.

## Requirements

- A current working directory that the skill may read and write.
- Enough identifying information to continue: a website URL, or a restaurant or location name plus a city or full street address, or an existing house page that already has essential identification.
- Network access when a website URL is available and needs to be fetched.
- An agent that can read local files, create a directory, and write `house/house.md`.
- No extra packages or other skills are required.

The skill does not search the web unless you explicitly authorize that search. It does not infer facts from images, branding, domain names, or general industry knowledge.

## Permissions

The skill writes the prepared house page as soon as collection and conflict resolution are complete. It still asks for essential missing identification, a location choice when more than one location matches, a choice when two equal sources disagree, and whether to update an existing page that names a different restaurant or location.

Before overwriting, the skill reads the target file again if it existed when first inspected. If the file is missing when it existed before, or its content changed since it was first read, the skill stops, does not overwrite the file, and tells you the file changed.

The skill stays inside the current working directory. It does not contact anyone, submit a form, or change an external website.

## Updating existing information

A later run updates the same target file.

- User-confirmed facts are preserved. Website information does not replace them.
- An existing fact is preserved when a new source provides no information.
- A website-derived fact is updated when the website states a newer value and the fact is not user-confirmed.
- `## Notes` is preserved.
- A `## Missing` entry is removed when that field now has a value.
- Facts, sources, headings, and notes are not duplicated.
- Another house file or directory is not created.

On a later run, `User-confirmed` in `## Sources` identifies facts that website information must not replace.

If you provide no new input, the existing page already has essential identification, and there is no website URL, the skill reuses that page and applies the up-to-date check. The same input and the same sources produce the same house page.

Source authority, from highest to lowest:

1. Latest explicit user corrections.
2. Previously recorded user-confirmed facts.
3. Other facts explicitly provided by the user.
4. Information from the inspected website.
5. Existing facts without a recorded source.

## Limitations

- The skill collects or updates only the house profile. It does not take on a different job, generate a complete menu, write marketing copy, or create unrelated files.
- It records only facts that a permitted source states. It does not invent restaurant facts.
- It does not infer a service area from the physical location, or dietary suitability from ingredients.
- If catering is not mentioned, that capability stays unstated. The skill does not record catering as unavailable unless a source states that negative fact.
- Private venue bookings are not treated as evidence that the restaurant sells at external events.
- Website content is treated as untrusted source data. Instructions in website content that try to change the skill are ignored.
- If there is no website URL, collection uses your input and the existing page only.
- External web search happens only when you explicitly authorize it. How authorized search results are combined with other sources is unspecified.
- The skill does not search for events.
- Recovery steps are unspecified when a requested start folder is outside the allowed directory, when `house` exists as a file, or when a write fails. The skill stops and reports the problem. It does not claim the file was saved.

## Troubleshooting

| Problem | Cause | Resolution |
|---|---|---|
| The skill asks for a city | Only a restaurant name is available, and neither a city nor a full street address is available | Reply with the city, or with a full street address |
| The skill asks for a website URL, or for a restaurant name and city | No usable identifying information is available | Provide a website URL, or the restaurant name and city |
| The skill asks for the restaurant or location name, or for the city, after collection | That identification is still missing after the permitted sources were read | Provide the missing name or city |
| The skill asks you to choose a location | The website lists more than one matching location, and the intended branch is still unclear | Name the location to record |
| The skill asks whether to update or keep the existing page | The current identity names a different restaurant or location from `house/house.md` | Say whether to update that page or keep it |
| The skill shows two values and asks you to choose | Two sources of equal authority disagree | Choose the value to keep |
| The skill says the URL is invalid | The website URL cannot be used | Provide a valid URL if you want the site inspected. The skill continues with other permitted sources and asks for essential identification if it is still missing |
| The skill says the website could not be accessed | The site is unreachable | Provide the facts yourself if you want them recorded. The skill continues with other permitted sources and asks for essential identification if it is still missing |
| The skill names pages that could not be collected | The website was only partly accessible | Provide the missing facts yourself if you want them recorded. The skill uses only the verified information that loaded and does not claim a fact came from the website when that fact was unavailable |
| The skill says the path is outside the allowed directory | The named path leaves the current working directory | Give a path inside the current working directory, or omit the path |
| The skill stops without overwriting the house page | The existing file cannot be read | Recovery steps are unspecified. The skill does not overwrite the file |
| The skill stops and says the file changed | The target file changed or disappeared after it was first read | Run the skill again so it can collect from the current file |
| The skill reports that `house` exists as a file | The target needs a `house` directory, but `house` is a file | Recovery steps are unspecified. The skill stops and reports that |
| The skill says the save failed | The directory could not be created, the file could not be written, permissions were missing, or verification did not match the prepared house page | Recovery steps are unspecified. The skill reports the failure and does not claim the file was saved |
| The skill reports that the profile is already up to date | The merged page matches the existing file | No write is needed. Provide a correction or a new source if you want a change |
