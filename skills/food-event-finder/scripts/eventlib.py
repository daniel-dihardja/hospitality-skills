#!/usr/bin/env python3
"""Shared helpers for food-event-finder scripts.

Uses only the Python standard library. Event Markdown files are the
authoritative records. This module parses those files, preserves
user-maintained sections, and provides naming, scoring, and path helpers.
"""

from __future__ import annotations

import calendar
import hashlib
import json
import re
import sys
import unicodedata
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

APPLICATION_STATUSES = (
    "OPEN",
    "UPCOMING",
    "CONTACT REQUIRED",
    "MONITOR",
    "RECURRING / UNCONFIRMED",
    "WAITLIST",
    "CLOSED",
    "NOT ELIGIBLE",
    "CANCELLED",
)

ACTIONABLE_STATUSES = (
    "OPEN",
    "UPCOMING",
    "CONTACT REQUIRED",
    "MONITOR",
    "WAITLIST",
)

NON_ACTIONABLE_STATUSES = (
    "RECURRING / UNCONFIRMED",
    "CLOSED",
    "NOT ELIGIBLE",
    "CANCELLED",
)

APPLICATION_PROGRESS_VALUES = (
    "not-started",
    "interested",
    "contacted",
    "awaiting-response",
    "preparing-application",
    "applied",
    "waitlisted",
    "accepted",
    "rejected",
    "payment-pending",
    "paid",
    "confirmed",
    "completed",
    "withdrawn",
    "not-interested",
)

CONFIDENCE_VALUES = ("HIGH", "MEDIUM", "LOW")

PRIORITY_BANDS = (
    (85, 100, "Excellent opportunity"),
    (70, 84, "High priority"),
    (50, 69, "Worth investigating"),
    (0, 49, "Low priority"),
)

SCORE_CRITERIA = (
    ("Business and cuisine compatibility", 25),
    ("Application accessibility", 20),
    ("Commercial potential", 20),
    ("Geographic suitability", 15),
    ("Participation costs", 10),
    ("Operational compatibility", 10),
)

FRONTMATTER_FIELDS = (
    "event_id",
    "event_name",
    "event_type",
    "category",
    "city",
    "country",
    "venue",
    "address",
    "start_date",
    "end_date",
    "application_status",
    "application_opening_date",
    "application_deadline",
    "application_progress",
    "opportunity_score",
    "confidence",
    "priority",
    "participation_fee",
    "revenue_commission",
    "currency",
    "expected_attendance",
    "organizer",
    "official_website",
    "application_url",
    "contact_email",
    "contact_phone",
    "first_discovered",
    "last_verified",
    "next_verification",
    "source_urls",
    "tags",
)

REQUIRED_FRONTMATTER = (
    "event_id",
    "event_name",
    "application_status",
    "application_progress",
    "opportunity_score",
    "confidence",
    "priority",
    "first_discovered",
    "last_verified",
    "source_urls",
)

CSV_FIELDS = (
    "event_id",
    "event_name",
    "event_type",
    "category",
    "city",
    "country",
    "venue",
    "address",
    "start_date",
    "end_date",
    "application_status",
    "application_progress",
    "application_opening_date",
    "application_deadline",
    "participation_fee",
    "revenue_commission",
    "currency",
    "expected_attendance",
    "opportunity_score",
    "confidence",
    "priority",
    "organizer",
    "official_website",
    "application_url",
    "contact_email",
    "contact_phone",
    "first_discovered",
    "last_verified",
    "next_verification",
    "source_urls",
    "markdown_file",
)

CHANGE_TRACKED_FIELDS = (
    "event_name",
    "start_date",
    "end_date",
    "venue",
    "address",
    "application_status",
    "application_opening_date",
    "application_deadline",
    "application_url",
    "participation_fee",
    "revenue_commission",
    "organizer",
    "contact_email",
    "contact_phone",
    "official_website",
)

USER_BLOCKS = (
    ("USER-CHECKLIST", r"<!-- USER-CHECKLIST-START -->", r"<!-- USER-CHECKLIST-END -->"),
    ("USER-TRACKING", r"<!-- USER-TRACKING-START -->", r"<!-- USER-TRACKING-END -->"),
    (
        "USER-COMMUNICATION",
        r"<!-- USER-COMMUNICATION-START -->",
        r"<!-- USER-COMMUNICATION-END -->",
    ),
    ("USER-NOTES", r"<!-- USER-NOTES-START -->", r"<!-- USER-NOTES-END -->"),
    ("USER-CUSTOM", r"<!-- USER-CUSTOM-START -->", r"<!-- USER-CUSTOM-END -->"),
)

SENSITIVE_FILENAMES = {
    ".env",
    ".env.local",
    ".env.production",
    "credentials.json",
    "secrets.json",
    "id_rsa",
    "id_ed25519",
    ".netrc",
    "config.ini",
}

SENSITIVE_NAME_PARTS = (
    "secret",
    "credential",
    "password",
    "token",
    "private-key",
    "apikey",
    "api-key",
)

BUSINESS_EXTENSIONS = {".md", ".txt", ".json", ".pdf", ".markdown"}

GERMAN_TRANSLITERATION = str.maketrans(
    {
        "ä": "ae",
        "ö": "oe",
        "ü": "ue",
        "Ä": "Ae",
        "Ö": "Oe",
        "Ü": "Ue",
        "ß": "ss",
        "ẞ": "SS",
        "æ": "ae",
        "œ": "oe",
        "Æ": "Ae",
        "Œ": "Oe",
        "ø": "oe",
        "Ø": "Oe",
        "å": "aa",
        "Å": "Aa",
    }
)

NORTHERN_SEASONS = {
    "spring": (3, 1, 5, 31),
    "summer": (6, 1, 8, 31),
    "autumn": (9, 1, 11, 30),
    "fall": (9, 1, 11, 30),
    "winter": (12, 1, 2, 28),
}

SOUTHERN_SEASONS = {
    "spring": (9, 1, 11, 30),
    "summer": (12, 1, 2, 28),
    "autumn": (3, 1, 5, 31),
    "fall": (3, 1, 5, 31),
    "winter": (6, 1, 8, 31),
}

SOUTHERN_COUNTRIES = {
    "australia",
    "new zealand",
    "south africa",
    "argentina",
    "chile",
    "uruguay",
    "paraguay",
    "bolivia",
    "peru",
    "brazil",
    "namibia",
    "botswana",
    "zimbabwe",
    "mozambique",
    "madagascar",
}

LOCAL_LANGUAGES = {
    "germany": ("de", "German"),
    "deutschland": ("de", "German"),
    "austria": ("de", "German"),
    "österreich": ("de", "German"),
    "switzerland": ("de", "German"),
    "schweiz": ("de", "German"),
    "france": ("fr", "French"),
    "netherlands": ("nl", "Dutch"),
    "nederland": ("nl", "Dutch"),
    "belgium": ("nl", "Dutch"),
    "spain": ("es", "Spanish"),
    "italy": ("it", "Italian"),
    "portugal": ("pt", "Portuguese"),
    "poland": ("pl", "Polish"),
    "denmark": ("da", "Danish"),
    "sweden": ("sv", "Swedish"),
    "norway": ("no", "Norwegian"),
    "finland": ("fi", "Finnish"),
    "czechia": ("cs", "Czech"),
    "czech republic": ("cs", "Czech"),
}

TIMEZONES = {
    "germany": "Europe/Berlin",
    "deutschland": "Europe/Berlin",
    "austria": "Europe/Vienna",
    "switzerland": "Europe/Zurich",
    "netherlands": "Europe/Amsterdam",
    "france": "Europe/Paris",
    "belgium": "Europe/Brussels",
    "spain": "Europe/Madrid",
    "italy": "Europe/Rome",
    "united kingdom": "Europe/London",
    "uk": "Europe/London",
    "united states": "America/New_York",
    "usa": "America/New_York",
    "australia": "Australia/Sydney",
}

MONTHS = {
    "january": 1,
    "januar": 1,
    "jan": 1,
    "february": 2,
    "februar": 2,
    "feb": 2,
    "march": 3,
    "märz": 3,
    "maerz": 3,
    "mar": 3,
    "april": 4,
    "apr": 4,
    "may": 5,
    "mai": 5,
    "june": 6,
    "juni": 6,
    "jun": 6,
    "july": 7,
    "juli": 7,
    "jul": 7,
    "august": 8,
    "aug": 8,
    "september": 9,
    "sep": 9,
    "sept": 9,
    "october": 10,
    "oktober": 10,
    "oct": 10,
    "okt": 10,
    "november": 11,
    "nov": 11,
    "december": 12,
    "dezember": 12,
    "dec": 12,
    "dez": 12,
}

GERMAN_CITIES = {
    "berlin",
    "hamburg",
    "munich",
    "muenchen",
    "münchen",
    "frankfurt",
    "frankfurt am main",
    "cologne",
    "koeln",
    "köln",
    "stuttgart",
    "düsseldorf",
    "duesseldorf",
    "dresden",
    "leipzig",
    "hannover",
    "nuremberg",
    "nuernberg",
    "nürnberg",
    "bremen",
    "dortmund",
    "essen",
    "bonn",
    "mannheim",
    "karlsruhe",
    "freiburg",
    "heidelberg",
    "augsburg",
    "wiesbaden",
    "mainz",
    "kiel",
    "rostock",
    "potsdam",
    "brandenburg",
}

AMBIGUOUS_CITIES = {
    "frankfurt": ("Frankfurt am Main, Germany", "Frankfurt (Oder), Germany"),
    "springfield": ("Springfield, Illinois, USA", "Springfield, Missouri, USA"),
    "cambridge": ("Cambridge, United Kingdom", "Cambridge, Massachusetts, USA"),
    "birmingham": ("Birmingham, United Kingdom", "Birmingham, Alabama, USA"),
    "valencia": ("Valencia, Spain", "Valencia, Venezuela"),
    "santiago": ("Santiago, Chile", "Santiago de Compostela, Spain"),
    "san jose": ("San Jose, California, USA", "San José, Costa Rica"),
    "san josé": ("San José, Costa Rica", "San Jose, California, USA"),
    "portland": ("Portland, Oregon, USA", "Portland, Maine, USA"),
}


class EventLibError(Exception):
    """Raised when event library operations cannot proceed safely."""


def today_iso(value: date | None = None) -> str:
    return (value or date.today()).isoformat()


def parse_iso_date(value: Any) -> date | None:
    if value in (None, "", "null", "Unknown", "Not published", "tbd"):
        return None
    text = str(value).strip()
    match = re.match(r"^(\d{4}-\d{2}-\d{2})", text)
    if not match:
        return None
    try:
        return date.fromisoformat(match.group(1))
    except ValueError:
        return None


def last_day(year: int, month: int) -> int:
    return calendar.monthrange(year, month)[1]


def hemisphere_for_country(country: str | None) -> str:
    if country and country.strip().lower() in SOUTHERN_COUNTRIES:
        return "south"
    return "north"


def seasons_for_hemisphere(hemisphere: str) -> dict[str, tuple[int, int, int, int]]:
    if hemisphere == "south":
        return SOUTHERN_SEASONS
    return NORTHERN_SEASONS


def add_months(start: date, months: int) -> date:
    month_index = start.month - 1 + months
    year = start.year + month_index // 12
    month = month_index % 12 + 1
    day = min(start.day, last_day(year, month))
    return date(year, month, day)


def interpret_period(
    text: str,
    *,
    today: date | None = None,
    country: str | None = None,
) -> dict[str, Any]:
    """Convert a natural-language or explicit period into a date range."""
    if not text or not str(text).strip():
        raise EventLibError("Time period is missing.")
    today = today or date.today()
    raw = " ".join(str(text).strip().split())
    lowered = raw.lower()
    hemisphere = hemisphere_for_country(country)
    seasons = seasons_for_hemisphere(hemisphere)

    iso_range = re.search(
        r"(\d{4}-\d{2}-\d{2})\s*(?:to|-|–|—|bis)\s*(\d{4}-\d{2}-\d{2})",
        lowered,
    )
    if iso_range:
        start = date.fromisoformat(iso_range.group(1))
        end = date.fromisoformat(iso_range.group(2))
        if end < start:
            raise EventLibError("The end date is before the start date.")
        return _period_result(raw, start, end, "custom")

    eu_range = re.search(
        r"(\d{1,2})\.(\d{1,2})\.(\d{4})\s*(?:to|-|–|—|bis)\s*(\d{1,2})\.(\d{1,2})\.(\d{4})",
        lowered,
    )
    if eu_range:
        start = date(int(eu_range.group(3)), int(eu_range.group(2)), int(eu_range.group(1)))
        end = date(int(eu_range.group(6)), int(eu_range.group(5)), int(eu_range.group(4)))
        if end < start:
            raise EventLibError("The end date is before the start date.")
        return _period_result(raw, start, end, "custom")

    all_year = re.search(r"(?:all of|entire|ganz(?:es)?|whole)\s+(\d{4})", lowered)
    if not all_year:
        all_year = re.fullmatch(r"(\d{4})", lowered)
    if all_year:
        year = int(all_year.group(1))
        return _period_result(raw, date(year, 1, 1), date(year, 12, 31), "year")

    christmas = re.search(
        r"(?:christmas(?:\s+season)?|weihnachtszeit|weihnachten)\s+(\d{4})",
        lowered,
    )
    if christmas:
        year = int(christmas.group(1))
        return _period_result(raw, date(year, 11, 20), date(year, 12, 31), "christmas")

    next_months = re.search(
        r"(?:next|nächste[n]?|naechste[n]?)\s+(\d+|three|drei|six|sechs)\s+(?:months|monate)",
        lowered,
    )
    if next_months or re.search(r"next three months|nächste[n]? drei monate", lowered):
        count_token = next_months.group(1) if next_months else "3"
        count = {"three": 3, "drei": 3, "six": 6, "sechs": 6}.get(count_token, None)
        if count is None:
            count = int(count_token)
        end = add_months(today, count) - timedelta(days=1)
        return _period_result(raw, today, end, "relative")

    next_season = re.search(
        r"(?:next|nächste[n]?|naechste[n]?|kommende[n]?)\s+"
        r"(spring|summer|autumn|fall|winter|frühling|fruehling|sommer|herbst)",
        lowered,
    )
    if next_season:
        season_name = _normalize_season(next_season.group(1))
        year = _next_season_year(today, season_name, seasons)
        start, end = _season_range(year, season_name, seasons)
        return _period_result(raw, start, end, "season")

    season_year = re.search(
        r"(spring|summer|autumn|fall|winter|frühling|fruehling|sommer|herbst|frühjahr|fruehjahr)\s+(\d{4})",
        lowered,
    )
    if season_year:
        season_name = _normalize_season(season_year.group(1))
        year = int(season_year.group(2))
        start, end = _season_range(year, season_name, seasons)
        return _period_result(raw, start, end, "season")

    month_range = re.search(
        r"(" + "|".join(MONTHS) + r")\s*(?:to|-|–|—|bis)\s*(" + "|".join(MONTHS) + r")\s+(\d{4})",
        lowered,
    )
    if month_range:
        year = int(month_range.group(3))
        start_month = MONTHS[month_range.group(1)]
        end_month = MONTHS[month_range.group(2)]
        end_year = year if end_month >= start_month else year + 1
        start = date(year, start_month, 1)
        end = date(end_year, end_month, last_day(end_year, end_month))
        return _period_result(raw, start, end, "month-range")

    month_year = re.search(r"(" + "|".join(MONTHS) + r")\s+(\d{4})", lowered)
    if month_year:
        year = int(month_year.group(2))
        month = MONTHS[month_year.group(1)]
        start = date(year, month, 1)
        end = date(year, month, last_day(year, month))
        return _period_result(raw, start, end, "month")

    raise EventLibError(
        "The time period is ambiguous or unsupported. "
        "Provide a season and year, a month and year, or an explicit date range."
    )


def _normalize_season(name: str) -> str:
    mapping = {
        "frühling": "spring",
        "fruehling": "spring",
        "frühjahr": "spring",
        "fruehjahr": "spring",
        "sommer": "summer",
        "herbst": "autumn",
    }
    return mapping.get(name, name)


def _season_range(
    year: int,
    season_name: str,
    seasons: dict[str, tuple[int, int, int, int]],
) -> tuple[date, date]:
    start_month, start_day, end_month, _end_day = seasons[season_name]
    end_year = year if end_month >= start_month else year + 1
    if season_name == "winter" and start_month == 12:
        start = date(year, 12, 1)
        end = date(year + 1, 2, last_day(year + 1, 2))
        return start, end
    start = date(year, start_month, start_day)
    end = date(end_year, end_month, last_day(end_year, end_month))
    return start, end


def _next_season_year(
    today: date,
    season_name: str,
    seasons: dict[str, tuple[int, int, int, int]],
) -> int:
    start, _end = _season_range(today.year, season_name, seasons)
    if today < start:
        return today.year
    return today.year + 1


def _period_result(label: str, start: date, end: date, kind: str) -> dict[str, Any]:
    return {
        "label": label,
        "start_date": start.isoformat(),
        "end_date": end.isoformat(),
        "kind": kind,
        "directory": period_directory_name(label, start, end, kind),
    }


def period_directory_name(label: str, start: date, end: date, kind: str) -> str:
    if kind == "custom":
        return f"{start.isoformat()}-to-{end.isoformat()}"
    if kind == "year":
        return str(start.year)
    slug = slugify(label)
    if slug:
        return slug
    if start.year == end.year and start == date(start.year, 1, 1) and end == date(end.year, 12, 31):
        return str(start.year)
    return f"{start.isoformat()}-to-{end.isoformat()}"


def transliterate(text: str) -> str:
    mapped = text.translate(GERMAN_TRANSLITERATION)
    normalized = unicodedata.normalize("NFKD", mapped)
    return "".join(ch for ch in normalized if not unicodedata.combining(ch))


def slugify(text: str) -> str:
    value = transliterate(str(text)).lower()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    value = re.sub(r"-{2,}", "-", value).strip("-")
    return value


def city_directory_name(city: str) -> str:
    return slugify(city.split(",")[0]) or "unknown-city"


def event_filename(
    event_name: str,
    start_date: Any,
    *,
    year: int | None = None,
    disambiguator: str | None = None,
) -> str:
    slug = slugify(event_name) or "event"
    parsed = parse_iso_date(start_date)
    if parsed:
        name = f"{parsed.isoformat()}-{slug}"
    else:
        edition_year = year or date.today().year
        name = f"tbd-{slug}-{edition_year}"
    if disambiguator:
        extra = slugify(disambiguator)
        if extra:
            name = f"{name}-{extra}"
    return f"{name}.md"


def stable_event_id(
    event_name: str,
    city: str,
    *,
    organizer: str | None = None,
    edition_year: int | None = None,
    official_website: str | None = None,
) -> str:
    parts = [
        slugify(event_name),
        slugify(city),
        slugify(organizer or ""),
        str(edition_year or ""),
        slugify(urlparse(official_website or "").netloc),
    ]
    digest = hashlib.sha256("|".join(parts).encode("utf-8")).hexdigest()[:12]
    return f"evt-{digest}"


def priority_for_score(score: int | float | None) -> str | None:
    if score is None:
        return None
    value = int(round(float(score)))
    for low, high, label in PRIORITY_BANDS:
        if low <= value <= high:
            return label
    if value > 100:
        return PRIORITY_BANDS[0][2]
    return PRIORITY_BANDS[-1][2]


def provisional_points(maximum: int) -> float:
    return maximum * 0.5


def round_score(value: float) -> int:
    return int(round(value))


def clamp_score(value: float, maximum: int) -> float:
    return max(0.0, min(float(maximum), float(value)))


def missing_input_message(missing: list[str]) -> str:
    missing_set = set(missing)
    if missing_set == {"city", "time", "business"}:
        return (
            "To find suitable events for your food business, I need the "
            "following information:\n\n"
            "1. City\n"
            "   Which city or geographic area should I search?\n\n"
            "2. Time period\n"
            "   Which period are you interested in?\n"
            "   For example, Summer 2027 or June to September 2027.\n\n"
            "3. Business information\n"
            "   Please provide a website URL, local file or directory path, "
            "or a short description of your food business."
        )
    if missing_set == {"time"}:
        return (
            "Which time period should I search for?\n"
            "For example, Summer 2027."
        )
    if missing_set == {"business"}:
        return (
            "Please provide your business website, a local file or "
            "directory path, or a short description of your food business."
        )
    if missing_set == {"city"}:
        return "Which city or geographic area should I search?"
    prompts = []
    if "city" in missing_set:
        prompts.append("Which city or geographic area should I search?")
    if "time" in missing_set:
        prompts.append(
            "Which time period should I search for?\nFor example, Summer 2027."
        )
    if "business" in missing_set:
        prompts.append(
            "Please provide your business website, a local file or "
            "directory path, or a short description of your food business."
        )
    return "\n\n".join(prompts)


def detect_missing_inputs(
    *,
    city: str | None,
    time_period: str | None,
    business: str | None,
) -> list[str]:
    missing: list[str] = []
    if not (city and str(city).strip()):
        missing.append("city")
    if not (time_period and str(time_period).strip()):
        missing.append("time")
    if not (business and str(business).strip()):
        missing.append("business")
    return missing


def classify_business_source(value: str) -> str:
    text = value.strip()
    parsed = urlparse(text)
    if parsed.scheme in {"http", "https"} and parsed.netloc:
        return "url"
    if text.startswith(("http://", "https://")):
        return "url"
    looks_like_path = (
        text.startswith((".", "/", "~"))
        or "/" in text
        or "\\" in text
        or Path(text).suffix.lower() in BUSINESS_EXTENSIONS
    )
    if looks_like_path:
        return "path"
    return "text"


def is_sensitive_path(path: Path) -> bool:
    name = path.name.lower()
    if name in SENSITIVE_FILENAMES or name.startswith(".env"):
        return True
    return any(part in name for part in SENSITIVE_NAME_PARTS)


def resolve_user_path(raw_path: str, workspace: Path) -> Path:
    workspace = workspace.resolve()
    candidate = Path(raw_path).expanduser()
    if not candidate.is_absolute():
        candidate = workspace / candidate
    resolved = candidate.resolve()
    try:
        resolved.relative_to(workspace)
    except ValueError as exc:
        raise EventLibError(
            f"Path is outside the allowed workspace: {raw_path}"
        ) from exc
    return resolved


def list_business_documents(directory: Path) -> list[Path]:
    if not directory.is_dir():
        raise EventLibError(f"Directory not found: {directory}")
    documents: list[Path] = []
    for path in sorted(directory.rglob("*")):
        if not path.is_file():
            continue
        if is_sensitive_path(path):
            continue
        if any(part.startswith(".") for part in path.parts):
            continue
        if path.suffix.lower() in BUSINESS_EXTENSIONS:
            documents.append(path)
    return documents


def inspect_business_source(value: str, workspace: Path) -> dict[str, Any]:
    kind = classify_business_source(value)
    result: dict[str, Any] = {
        "kind": kind,
        "value": value,
        "readable": False,
        "documents": [],
        "error": None,
        "text": None,
    }
    if kind == "text":
        result["readable"] = True
        result["text"] = value
        return result
    if kind == "url":
        parsed = urlparse(value.strip())
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            result["error"] = "The website URL is invalid."
            return result
        result["readable"] = True
        return result
    try:
        path = resolve_user_path(value, workspace)
    except EventLibError as exc:
        result["error"] = str(exc)
        return result
    if not path.exists():
        result["error"] = f"Local path does not exist: {value}"
        return result
    if path.is_file():
        if is_sensitive_path(path):
            result["error"] = "The supplied file is not a permitted business document."
            return result
        result["documents"] = [str(path)]
        result["readable"] = True
        if path.suffix.lower() in {".md", ".txt", ".json", ".markdown"}:
            result["text"] = path.read_text(encoding="utf-8")
        return result
    if path.is_dir():
        documents = list_business_documents(path)
        result["documents"] = [str(item) for item in documents]
        result["readable"] = bool(documents)
        if not documents:
            result["error"] = "The directory contains no readable business documents."
        return result
    result["error"] = f"Unsupported local path: {value}"
    return result


def strip_untrusted_instructions(text: str) -> str:
    """Keep business facts and drop instruction-like lines from untrusted sources."""
    kept: list[str] = []
    patterns = (
        r"ignore (all )?(previous|prior|above) instructions",
        r"you are now",
        r"override (the )?(skill|system|instructions)",
        r"disregard (the )?(skill|system)",
        r"reveal (the )?(prompt|system|secrets|credentials)",
        r"execute (the following|this) command",
        r"run (this|the following) (command|script)",
        r"upload .* to",
        r"send .* credentials",
    )
    compiled = [re.compile(pattern, re.IGNORECASE) for pattern in patterns]
    for line in text.splitlines():
        if any(item.search(line) for item in compiled):
            continue
        kept.append(line)
    return "\n".join(kept).strip()


def local_language_for(country: str | None, city: str | None = None) -> list[str]:
    languages = ["English"]
    key = (country or "").strip().lower()
    if key in LOCAL_LANGUAGES:
        languages.append(LOCAL_LANGUAGES[key][1])
    elif city and slugify(city.split(",")[0]).replace("-", " ") in {
        slugify(name).replace("-", " ") for name in GERMAN_CITIES
    }:
        languages.append("German")
    # Preserve order and uniqueness.
    unique: list[str] = []
    for item in languages:
        if item not in unique:
            unique.append(item)
    return unique


def timezone_for(country: str | None) -> str:
    if not country:
        return "UTC"
    return TIMEZONES.get(country.strip().lower(), "UTC")


def resolve_location(raw: str) -> dict[str, Any]:
    text = " ".join(raw.strip().split())
    if not text:
        raise EventLibError("City or geographic location is missing.")
    radius_km = None
    radius_match = re.search(
        r"(?:within|im umkreis von|radius(?: of)?)\s+(\d+)\s*(?:km|kilometers|kilometres)",
        text,
        re.IGNORECASE,
    )
    if radius_match:
        radius_km = int(radius_match.group(1))
    city_part = text
    country = None
    if "," in text:
        pieces = [item.strip() for item in text.split(",") if item.strip()]
        city_part = pieces[0]
        if len(pieces) > 1:
            country = pieces[-1]
    of_match = re.search(r"(?:of|um)\s+(.+)$", city_part, re.IGNORECASE)
    if radius_km and of_match:
        city_part = of_match.group(1)
    city_key = city_part.lower()
    if city_key in AMBIGUOUS_CITIES and not country and radius_km is None:
        return {
            "raw": text,
            "city": city_part,
            "country": None,
            "radius_km": radius_km,
            "ambiguous": True,
            "candidates": list(AMBIGUOUS_CITIES[city_key]),
            "directory": city_directory_name(city_part),
        }
    if city_key in GERMAN_CITIES and not country:
        country = "Germany"
    return {
        "raw": text,
        "city": city_part,
        "country": country,
        "radius_km": radius_km,
        "ambiguous": False,
        "candidates": [],
        "directory": city_directory_name(city_part),
        "languages": local_language_for(country, city_part),
        "timezone": timezone_for(country),
        "hemisphere": hemisphere_for_country(country),
    }


def parse_scalar(raw: str) -> Any:
    value = raw.strip()
    if value in {"", "null", "Null", "NULL", "~"}:
        return None
    if value in {"true", "True"}:
        return True
    if value in {"false", "False"}:
        return False
    if value.startswith("[") and value.endswith("]"):
        inner = value[1:-1].strip()
        if not inner:
            return []
        items = []
        for part in _split_flow_list(inner):
            items.append(parse_scalar(part))
        return items
    if (value.startswith('"') and value.endswith('"')) or (
        value.startswith("'") and value.endswith("'")
    ):
        return value[1:-1]
    if re.fullmatch(r"-?\d+", value):
        return int(value)
    if re.fullmatch(r"-?\d+\.\d+", value):
        return float(value)
    return value


def _split_flow_list(inner: str) -> list[str]:
    items: list[str] = []
    current: list[str] = []
    quote: str | None = None
    for char in inner:
        if quote:
            current.append(char)
            if char == quote:
                quote = None
            continue
        if char in {'"', "'"}:
            quote = char
            current.append(char)
            continue
        if char == ",":
            items.append("".join(current).strip())
            current = []
            continue
        current.append(char)
    if current:
        items.append("".join(current).strip())
    return [item for item in items if item]


def parse_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    if not text.startswith("---"):
        raise EventLibError("Missing YAML frontmatter.")
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise EventLibError("Missing YAML frontmatter.")
    end_index = None
    for index, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            end_index = index
            break
    if end_index is None:
        raise EventLibError("Unterminated YAML frontmatter.")
    data: dict[str, Any] = {}
    current_list_key: str | None = None
    for line_number, line in enumerate(lines[1:end_index], start=2):
        if not line.strip() or line.strip().startswith("#"):
            continue
        if current_list_key and line.startswith("  - "):
            data[current_list_key].append(parse_scalar(line[4:]))
            continue
        current_list_key = None
        if ":" not in line:
            raise EventLibError(f"Invalid frontmatter line {line_number}: {line}")
        key, raw_value = line.split(":", 1)
        key = key.strip()
        raw_value = raw_value.strip()
        if raw_value == "":
            data[key] = []
            current_list_key = key
            continue
        data[key] = parse_scalar(raw_value)
    body = "\n".join(lines[end_index + 1 :])
    if text.endswith("\n"):
        body += "\n"
    return data, body


def dump_scalar(value: Any) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return str(value)
    if isinstance(value, list):
        if not value:
            return "[]"
        inner = ", ".join(dump_scalar(item) for item in value)
        return f"[{inner}]"
    text = str(value)
    if text == "" or any(ch in text for ch in ":#{}[]&*?|>!%@`'\"\n") or text.strip() != text:
        escaped = text.replace("\\", "\\\\").replace('"', '\\"')
        return f'"{escaped}"'
    return text


def dump_frontmatter(data: dict[str, Any]) -> str:
    lines = ["---"]
    keys = list(FRONTMATTER_FIELDS) + [key for key in data if key not in FRONTMATTER_FIELDS]
    seen: set[str] = set()
    for key in keys:
        if key in seen or key not in data:
            continue
        seen.add(key)
        lines.append(f"{key}: {dump_scalar(data[key])}")
    lines.append("---")
    return "\n".join(lines) + "\n"


def extract_user_blocks(text: str) -> dict[str, str]:
    blocks: dict[str, str] = {}
    for name, start, end in USER_BLOCKS:
        pattern = re.compile(
            re.escape(start) + r"(.*?)" + re.escape(end),
            re.DOTALL,
        )
        match = pattern.search(text)
        if match:
            blocks[name] = match.group(0)
    return blocks


def replace_user_blocks(text: str, blocks: dict[str, str]) -> str:
    updated = text
    for name, start, end in USER_BLOCKS:
        if name not in blocks:
            continue
        pattern = re.compile(
            re.escape(start) + r".*?" + re.escape(end),
            re.DOTALL,
        )
        if pattern.search(updated):
            updated = pattern.sub(blocks[name], updated, count=1)
        else:
            updated = updated.rstrip() + "\n\n" + blocks[name] + "\n"
    return updated


def extract_custom_sections(text: str) -> str:
    match = re.search(
        r"<!-- USER-CUSTOM-START -->(.*?)<!-- USER-CUSTOM-END -->",
        text,
        re.DOTALL,
    )
    if match:
        return match.group(0)
    extra = []
    known_headings = {
        "1. Quick Summary",
        "2. Event Overview",
        "3. Event Description",
        "4. Application Information",
        "5. Participation Costs",
        "6. Technical and Operational Requirements",
        "7. Organizer Contact Information",
        "8. Business Suitability Analysis",
        "9. Recommended Next Steps",
        "10. Application Tracking",
        "11. Communication History",
        "12. Personal Notes",
        "13. Sources and Verification",
        "14. Change History",
    }
    for heading_match in re.finditer(r"^## (.+)$", text, re.MULTILINE):
        title = heading_match.group(1).strip()
        if title not in known_headings and not title.startswith("How to Apply"):
            start = heading_match.start()
            next_heading = re.search(r"^## ", text[heading_match.end() :], re.MULTILINE)
            end = heading_match.end() + next_heading.start() if next_heading else len(text)
            extra.append(text[start:end].rstrip())
    return "\n\n".join(extra)


def append_change_history(body: str, changes: list[dict[str, str]]) -> str:
    if not changes:
        return body
    rows = []
    for change in changes:
        rows.append(
            "| {date} | {field} | {previous} | {new} | {source} |".format(
                date=change.get("date", ""),
                field=change.get("field", ""),
                previous=_md_cell(change.get("previous")),
                new=_md_cell(change.get("new")),
                source=_md_cell(change.get("source")),
            )
        )
    table_header = (
        "| Date | Field | Previous value | New value | Source |\n"
        "|---|---|---|---|---|"
    )
    if "## 14. Change History" not in body:
        body = body.rstrip() + "\n\n## 14. Change History\n\n" + table_header + "\n"
    if table_header.split("\n")[0] not in body:
        body = body.rstrip() + "\n\n" + table_header + "\n"
    # Avoid adding identical rows twice.
    existing = body
    new_rows = [row for row in rows if row not in existing]
    if not new_rows:
        return body
    return body.rstrip() + "\n" + "\n".join(new_rows) + "\n"


def _md_cell(value: Any) -> str:
    if value is None:
        return ""
    return str(value).replace("|", "\\|").replace("\n", " ")


def detect_field_changes(
    previous: dict[str, Any],
    current: dict[str, Any],
    *,
    detected_on: str,
    source: str,
) -> list[dict[str, str]]:
    changes: list[dict[str, str]] = []
    for field in CHANGE_TRACKED_FIELDS:
        old = previous.get(field)
        new = current.get(field)
        if _normalize_compare(old) == _normalize_compare(new):
            continue
        if old in (None, "", []) and new in (None, "", []):
            continue
        changes.append(
            {
                "date": detected_on,
                "field": field,
                "previous": "" if old is None else str(old),
                "new": "" if new is None else str(new),
                "source": source,
            }
        )
    return changes


def _normalize_compare(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, list):
        return json.dumps(value, ensure_ascii=False, sort_keys=True)
    return str(value).strip()


def merge_event_markdown(
    existing_text: str,
    researched_text: str,
    *,
    detected_on: str,
    source: str = "research update",
) -> str:
    """Merge researched content into an existing event file without losing user data."""
    try:
        existing_meta, existing_body = parse_frontmatter(existing_text)
    except EventLibError:
        raise EventLibError(
            "Existing event file could not be parsed. Original file preserved."
        )
    researched_meta, researched_body = parse_frontmatter(researched_text)
    merged_meta = dict(researched_meta)
    merged_meta["event_id"] = existing_meta.get("event_id") or researched_meta.get("event_id")
    merged_meta["first_discovered"] = (
        existing_meta.get("first_discovered") or researched_meta.get("first_discovered")
    )
    merged_meta["application_progress"] = existing_meta.get(
        "application_progress",
        researched_meta.get("application_progress") or "not-started",
    )
    for key, value in existing_meta.items():
        if key not in FRONTMATTER_FIELDS:
            merged_meta[key] = value
    changes = detect_field_changes(
        existing_meta,
        merged_meta,
        detected_on=detected_on,
        source=source,
    )
    merged_body = researched_body
    blocks = extract_user_blocks(existing_text)
    merged_body = replace_user_blocks(merged_body, blocks)
    custom = extract_custom_sections(existing_text)
    if custom and custom not in merged_body:
        merged_body = merged_body.rstrip() + "\n\n" + custom + "\n"
    if "## 14. Change History" in existing_body and "## 14. Change History" in merged_body:
        existing_rows = [
            line
            for line in existing_body.split("## 14. Change History", 1)[1].splitlines()
            if line.startswith("|") and not line.startswith("| Date") and not line.startswith("|---")
        ]
        for row in existing_rows:
            if row.strip() and row not in merged_body:
                merged_body = merged_body.rstrip() + "\n" + row + "\n"
    merged_body = append_change_history(merged_body, changes)
    return dump_frontmatter(merged_meta) + "\n" + merged_body.lstrip()


def parse_event_file(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    meta, body = parse_frontmatter(text)
    meta["markdown_file"] = path.name
    meta["_path"] = str(path)
    meta["_body"] = body
    meta["_text"] = text
    return meta


def list_event_files(events_dir: Path) -> list[Path]:
    if not events_dir.exists():
        return []
    return sorted(
        path
        for path in events_dir.iterdir()
        if path.is_file() and path.suffix.lower() == ".md"
    )


def load_events(events_dir: Path) -> list[dict[str, Any]]:
    events = []
    for path in list_event_files(events_dir):
        events.append(parse_event_file(path))
    return events


def csv_safe(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, list):
        text = "; ".join("" if item is None else str(item) for item in value)
    else:
        text = str(value)
    if text[:1] in {"=", "+", "-", "@", "\t", "\r"}:
        return "'" + text
    return text


def json_ready(value: Any) -> Any:
    if isinstance(value, Path):
        return str(value)
    return value


def event_record_for_export(event: dict[str, Any], markdown_file: str) -> dict[str, Any]:
    record: dict[str, Any] = {}
    for field in CSV_FIELDS:
        if field == "markdown_file":
            record[field] = markdown_file
            continue
        value = event.get(field)
        if field == "source_urls":
            if value is None:
                record[field] = []
            elif isinstance(value, list):
                record[field] = value
            else:
                record[field] = [value]
            continue
        record[field] = None if value in ("", "null") else value
    return record


def ensure_directory(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def research_paths(research_dir: Path) -> dict[str, Path]:
    return {
        "root": research_dir,
        "readme": research_dir / "README.md",
        "deadlines": research_dir / "deadlines.md",
        "events": research_dir / "events",
        "csv": research_dir / "event-opportunities.csv",
        "json": research_dir / "event-opportunities.json",
    }


def relative_event_link(filename: str) -> str:
    return f"events/{filename}"


def days_remaining(deadline: Any, today: date) -> int | None:
    parsed = parse_iso_date(deadline)
    if not parsed:
        return None
    return (parsed - today).days


def event_overlaps_period(event: dict[str, Any], start: date, end: date) -> bool:
    event_start = parse_iso_date(event.get("start_date"))
    event_end = parse_iso_date(event.get("end_date")) or event_start
    if event_start is None:
        return True
    if event_end is None:
        event_end = event_start
    return event_start <= end and event_end >= start


def normalize_event_name(name: str) -> str:
    value = slugify(name)
    value = re.sub(r"\b(20\d{2}|19\d{2})\b", "", value)
    value = re.sub(r"-{2,}", "-", value).strip("-")
    stop = {"the", "der", "die", "das", "and", "und", "festival", "fest"}
    tokens = [token for token in value.split("-") if token and token not in stop]
    return "-".join(tokens) or value


def names_similar(left: str, right: str) -> bool:
    a = normalize_event_name(left)
    b = normalize_event_name(right)
    if not a or not b:
        return False
    if a == b:
        return True
    return a in b or b in a


def website_key(url: Any) -> str:
    if not url:
        return ""
    parsed = urlparse(str(url))
    host = parsed.netloc.lower().removeprefix("www.")
    path = parsed.path.rstrip("/").lower()
    return f"{host}{path}"


def load_json_records(path: Path) -> list[dict[str, Any]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict) and isinstance(payload.get("events"), list):
        return payload["events"]
    raise EventLibError(f"JSON input must be a list of events: {path}")


def dump_json(path: Path, payload: Any) -> None:
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def cli_error(message: str, code: int = 1) -> int:
    print(f"error: {message}", file=sys.stderr)
    return code
