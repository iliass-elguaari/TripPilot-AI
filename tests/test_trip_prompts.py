from datetime import date

from itinerary_calendar import split_days
from trip_prompts import DAY_HEADING_FORMAT, plan_prompt, research_prompt, trip_dates

START = date(2026, 12, 10)


def test_trip_dates_covers_every_day_inclusive():
    # 7 days starting Thu Dec 10 end on Wed Dec 16, not Dec 17
    assert trip_dates(START, 7) == "Thu Dec 10, 2026 to Wed Dec 16, 2026"


def test_one_day_trip_is_a_single_date():
    assert trip_dates(START, 1) == "Thu Dec 10, 2026"


def test_trip_across_new_year():
    assert trip_dates(date(2026, 12, 30), 4) == "Wed Dec 30, 2026 to Sat Jan 02, 2027"


def test_both_prompts_include_the_dates():
    dates = trip_dates(START, 3)
    assert dates in research_prompt("Lisbon", 3, "Budget", "Food & Culture", START)
    assert dates in plan_prompt("Lisbon", 3, "Budget", "Food & Culture", START, "research")


def test_plan_prompt_keeps_the_preferences_and_research():
    prompt = plan_prompt("Lisbon", 3, "Luxury", "Nightlife", START, "Time Out Market, Bairro Alto")
    assert "Destination: Lisbon" in prompt
    assert "Respect the Luxury budget level" in prompt
    assert "Prioritize Nightlife experiences" in prompt
    assert "Time Out Market, Bairro Alto" in prompt
    assert "Number the days 1 to 3" in prompt


def test_heading_format_we_ask_for_is_one_the_calendar_reads():
    # If someone changes the format in the prompt, this fails before the calendar silently breaks.
    plan = "\n".join(DAY_HEADING_FORMAT.format(n=n).replace("<short title for the day>", f"Title {n}") + "\nstuff"
                     for n in (1, 2, 3))
    assert [(n, t) for n, t, _ in split_days(plan)] == [(1, "Title 1"), (2, "Title 2"), (3, "Title 3")]
