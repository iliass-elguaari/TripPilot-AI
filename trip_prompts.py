"""The messages sent to the two agents.

Kept out of travel_agent.py (no Streamlit or OpenAI import) so they can be
tested on their own, like the calendar export.
"""
from datetime import date, timedelta

# The calendar export (itinerary_calendar.split_days) makes one event per
# "Day N" heading. If the planner doesn't write those headings, the whole trip
# ends up in a single calendar event, so the planner is told the exact format.
DAY_HEADING_FORMAT = "## Day {n}: <short title for the day>"


def trip_dates(start_date: date, num_days: int) -> str:
    """'Dec 10 to Dec 16, 2026' style range for the prompt (one day: just that date)."""
    end_date = start_date + timedelta(days=num_days - 1)
    if num_days == 1:
        return start_date.strftime("%a %b %d, %Y")
    return f"{start_date.strftime('%a %b %d, %Y')} to {end_date.strftime('%a %b %d, %Y')}"


def research_prompt(destination: str, num_days: int, budget: str, travel_style: str, start_date: date) -> str:
    return f"""
Research {destination} for a {num_days} day trip ({trip_dates(start_date, num_days)}).

Traveler preferences:
- Budget level: {budget}
- Travel style: {travel_style}

Find activities, attractions, restaurants, and accommodations
that match these preferences and are open during those dates
(watch for seasonal closures and events happening then).
""".strip()


def plan_prompt(destination: str, num_days: int, budget: str, travel_style: str, start_date: date, research: str) -> str:
    return f"""
Destination: {destination}
Duration: {num_days} days
Dates: {trip_dates(start_date, num_days)}
Budget: {budget}
Travel Style: {travel_style}
Research Results: {research}

Create a personalized day-by-day itinerary based on this research.

Make sure to:
- Respect the {budget} budget level
- Prioritize {travel_style} experiences
- Recommend matching attractions and activities
- Suggest restaurants appropriate for the travel style
- Suggest accommodations appropriate for the budget
- Organize everything into a practical daily schedule that fits the dates (weekday closures, season, weather)

Format:
- Start each day with its own heading line, exactly like this: {DAY_HEADING_FORMAT.format(n=1)}
- Number the days 1 to {num_days}, one heading per day, with no extra "Day" headings (put any summary or tips after the last day under a different heading)
""".strip()
