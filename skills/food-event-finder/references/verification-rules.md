# Verification rules

Apply these rules to every event.

## Accuracy

Never fabricate event names, dates, locations, application deadlines, application links, organizer names, email addresses, telephone numbers, attendance figures, participation fees, vendor eligibility, or technical requirements.

Use `Unknown` or `Not published` in human-readable sections when information is unavailable. Use `null` for unknown structured metadata.

## Source verification

Every event must include at least one supporting source URL.

Provide direct links to the official event website, application page, registration form, application PDF, organizer website, and other supporting sources when they exist.

Record the verification date. Where possible, identify which source supports each important fact.

## Conflicting information

When sources conflict:

- Prefer the most recent authoritative source.
- Check that both sources refer to the same event edition.
- Document unresolved discrepancies in Verification Notes.
- Reduce confidence when necessary.
- Do not silently select uncertain information.

## Historical data

Label historical information with its original year.

A previous year's participation fee is not a current fee. A previous year's application form is not an active application form.

## Application status

Assign exactly one status. Evaluate it against the current date.

- `OPEN`: Applications are currently accepted, verified against a relevant current source.
- `UPCOMING`: The application opening date or upcoming registration period has been officially announced.
- `CONTACT REQUIRED`: A relevant organizer contact exists, but an active application process could not be verified.
- `MONITOR`: The event is confirmed, but vendor information has not yet been published.
- `RECURRING / UNCONFIRMED`: A previous edition exists, but the requested future edition has not been officially confirmed.
- `WAITLIST`: The organizer explicitly offers a waiting list.
- `CLOSED`: The application deadline has passed or the organizer has explicitly closed applications.
- `NOT ELIGIBLE`: Published requirements exclude the supplied business.
- `CANCELLED`: The event has officially been cancelled.

Keep application status separate from the user's application progress. Never change user-controlled progress from web research alone.

## Missing events

If an existing event is no longer found online, keep its Markdown file, preserve verified information, record that revalidation failed, and flag it for manual verification. Do not classify it as cancelled unless an authoritative source says so.

## Next verification

Set `next_verification` from the current date:

- `OPEN` with a deadline within 14 days: 2 days later
- `OPEN` otherwise: 7 days later
- `UPCOMING` or `WAITLIST`: 7 days later, or the day after a published opening date if sooner
- `CONTACT REQUIRED` or `MONITOR`: 14 days later
- `RECURRING / UNCONFIRMED`: 30 days later
- `CLOSED`, `NOT ELIGIBLE`, or `CANCELLED`: null unless the user asks to keep watching
