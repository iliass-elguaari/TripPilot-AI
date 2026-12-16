"""Calendar export for TripPilot AI.

Kept in its own file (no Streamlit import) so it can be tested on its own.
"""
import hashlib
import re
import unicodedata
from datetime import date, datetime, timedelta

from icalendar import Calendar, Event

# A day heading is a line that starts with "Day N", optionally wrapped in
# markdown: "**Day 1: Welcome to Rome**", "## Day 2 - Florence", "Day 3".
# Only lines that START with it count, so "save energy for Day 3" in the
# middle of a sentence doesn't start a new day.
DAY_HEADING = re.compile(
    r'^[ \t]*(?:#{1,6}[ \t]*)?(?:\*\*|__)?[ \t]*Day[ \t]+(\d+)\b[ \t]*[:\-–—]?[ \t]*(.*?)[ \t]*(?:\*\*|__)?[ \t]*$',
    re.MULTILINE | re.IGNORECASE,
)


def split_days(plan_text: str):
    """Return [(day_number, title, body), ...] in the order they appear.

    title is the text after "Day N:" on the heading line ("" if none).
    If the AI repeats a day number (e.g. in a summary at the end), only the
    first one is kept so the calendar doesn't get duplicate events.
    """
    headings = list(DAY_HEADING.finditer(plan_text))
    days = []
    seen = set()
    for i, match in enumerate(headings):
        day_num = int(match.group(1))
        body_end = headings[i + 1].start() if i + 1 < len(headings) else len(plan_text)
        if day_num in seen or day_num < 1:
            continue
        seen.add(day_num)
        title = match.group(2).strip()
        body = plan_text[match.end():body_end].strip()
        days.append((day_num, title, body))
    return days


def to_plain_text(markdown_text: str) -> str:
    """Strip the markdown the AI writes so calendar apps show clean text.

    Removes bold/italic markers, heading #'s and "---" separators, and keeps
    "- " bullets since they read fine as plain text.
    """
    lines = []
    for line in markdown_text.splitlines():
        if re.fullmatch(r'\s*(?:-{3,}|\*{3,}|_{3,})\s*', line):
            continue  # horizontal rule
        line = re.sub(r'^(\s*)#{1,6}\s+', r'\1', line)        # headings
        line = re.sub(r'(\*\*|__)(.+?)\1', r'\2', line)          # **bold**
        line = re.sub(r'(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])', r'\1', line)  # *italic*
        line = re.sub(r'^(\s*)[*+]\s+', r'\1- ', line)          # "* item" -> "- item"
        lines.append(line.rstrip())
    text = "\n".join(lines)
    return re.sub(r'\n{3,}', '\n\n', text).strip()


def _event_uid(plan_text: str, start_date: date, day_num: int) -> str:
    """A UID that's the same every time for the same plan, start date and day.

    Calendar files need a UID on every event (Outlook and Apple Calendar can
    refuse or mix up events without one). Making it stable means importing
    the same .ics twice updates the events instead of creating duplicates.
    """
    digest = hashlib.sha1(f"{start_date.isoformat()}\n{plan_text}".encode("utf-8")).hexdigest()[:16]
    return f"{digest}-day{day_num}@trippilot"


def _all_day_event(summary: str, description: str, day: date, uid: str, location: str = "") -> Event:
    event = Event()
    event.add('uid', uid)
    event.add('summary', summary)
    event.add('description', description)
    if location:
        # Calendar apps show this under the title and can open it in Maps
        event.add('location', location)
    event.add('dtstart', day)
    # For all-day events, the end date is the NEXT day
    event.add('dtend', day + timedelta(days=1))
    event.add('dtstamp', datetime.now())
    return event


def ics_file_name(destination: str) -> str:
    """File name for the download: "Québec City" -> "quebec-city-trip.ics".

    With two trips downloaded, both used to be travel_itinerary.ics and the
    second one became "travel_itinerary (1).ics". Falls back to that old name
    when there is no destination.
    """
    ascii_text = unicodedata.normalize("NFKD", destination).encode("ascii", "ignore").decode("ascii")
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_text.lower()).strip("-")[:40].strip("-")
    return f"{slug}-trip.ics" if slug else "travel_itinerary.ics"


def generate_ics_content(plan_text: str, start_date: date, destination: str = "") -> bytes:
    """Turn the itinerary text into an .ics calendar file (one all-day event per day).

    With a destination, every event gets it as its location and the calendar
    is named "Trip to <destination>" (shown by apps that import it as a new calendar).
    """
    destination = destination.strip()
    cal = Calendar()
    cal.add('prodid', '-//TripPilot AI//github.com//')
    cal.add('version', '2.0')
    if destination:
        cal.add('x-wr-calname', f"Trip to {destination}")

    days = split_days(plan_text)

    if not days:
        # Fallback: the AI didn't use "Day N" headings, so make one event with everything
        cal.add_component(_all_day_event(
            "Travel Itinerary", to_plain_text(plan_text), start_date,
            _event_uid(plan_text, start_date, 0), destination,
        ))
    else:
        for day_num, title, body in days:
            current_date = start_date + timedelta(days=day_num - 1)
            summary = f"Day {day_num}: {title}" if title else f"Day {day_num} Itinerary"
            cal.add_component(_all_day_event(
                summary, to_plain_text(body), current_date,
                _event_uid(plan_text, start_date, day_num), destination,
            ))

    return cal.to_ical()
