"""Calendar export for TripPilot AI.

Kept in its own file (no Streamlit import) so it can be tested on its own.
"""
import re
from datetime import date, datetime, timedelta

from icalendar import Calendar, Event


def generate_ics_content(plan_text: str, start_date: date) -> bytes:
    """Turn the itinerary text into an .ics calendar file (one all-day event per day)."""
    cal = Calendar()
    cal.add('prodid', '-//TripPilot AI//github.com//')
    cal.add('version', '2.0')

    # Find "Day 1 ...", "Day 2 ..." in the AI's text
    day_pattern = re.compile(r'Day (\d+)[:\s]+(.*?)(?=Day \d+|$)', re.DOTALL)
    days = day_pattern.findall(plan_text)

    if not days:
        # Fallback: the AI didn't use "Day N" headings, so make one event with everything
        event = Event()
        event.add('summary', "Travel Itinerary")
        event.add('description', plan_text)
        event.add('dtstart', start_date)
        event.add('dtend', start_date + timedelta(days=1))
        event.add('dtstamp', datetime.now())
        cal.add_component(event)
    else:
        for day_num, day_content in days:
            current_date = start_date + timedelta(days=int(day_num) - 1)

            event = Event()
            event.add('summary', f"Day {day_num} Itinerary")
            event.add('description', day_content.strip())
            event.add('dtstart', current_date)
            # For all-day events, the end date is the NEXT day
            event.add('dtend', current_date + timedelta(days=1))
            event.add('dtstamp', datetime.now())
            cal.add_component(event)

    return cal.to_ical()
