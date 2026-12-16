from datetime import date
from pathlib import Path

from icalendar import Calendar

from itinerary_calendar import generate_ics_content, ics_file_name, split_days, to_plain_text

SAMPLE = (Path(__file__).parent.parent / "sample_itinerary.md").read_text(encoding="utf-8")
START = date(2026, 12, 10)


def events(plan_text, start=START):
    cal = Calendar.from_ical(generate_ics_content(plan_text, start))
    return [c for c in cal.walk() if c.name == "VEVENT"]


def test_sample_itinerary_gives_one_event_per_day():
    evs = events(SAMPLE)
    assert [str(e["summary"]) for e in evs] == [
        "Day 1: Welcome to Rome",
        "Day 2: Discovering Florence",
        "Day 3: Serenity in Tuscany's Countryside",
    ]


def test_days_land_on_consecutive_all_day_dates():
    evs = events(SAMPLE)
    assert [e["dtstart"].dt for e in evs] == [date(2026, 12, 10), date(2026, 12, 11), date(2026, 12, 12)]
    # all-day events end the next day
    assert all((e["dtend"].dt - e["dtstart"].dt).days == 1 for e in evs)


def test_descriptions_have_no_markdown():
    for e in events(SAMPLE):
        text = str(e["description"])
        assert "**" not in text
        assert "---" not in text
        assert text.startswith("Morning:")


def test_day_mentioned_mid_sentence_is_not_a_new_day():
    plan = "Day 1: Arrive\nRest up and save energy for Day 3.\nDay 2: Hike\nTrail in the morning."
    days = split_days(plan)
    assert [(n, t) for n, t, _ in days] == [(1, "Arrive"), (2, "Hike")]
    assert "save energy for Day 3" in days[0][2]


def test_heading_styles_are_recognized():
    plan = "## Day 1 - Arrive\na\n**Day 2: Museums**\nb\n### day 3\nc\n__Day 4 — Beach__\nd"
    assert [(n, t) for n, t, _ in split_days(plan)] == [
        (1, "Arrive"), (2, "Museums"), (3, ""), (4, "Beach"),
    ]


def test_day_without_title_gets_default_summary():
    assert str(events("Day 1\nwalk around")[0]["summary"]) == "Day 1 Itinerary"


def test_repeated_day_number_is_not_duplicated():
    plan = "Day 1: Rome\na\nDay 2: Florence\nb\n\nRecap\nDay 1: Rome again\nc"
    assert [str(e["summary"]) for e in events(plan)] == ["Day 1: Rome", "Day 2: Florence"]


def test_no_day_headings_falls_back_to_one_event():
    evs = events("Just **relax** by the pool all week.")
    assert len(evs) == 1
    assert str(evs[0]["summary"]) == "Travel Itinerary"
    assert str(evs[0]["description"]) == "Just relax by the pool all week."
    assert evs[0]["dtstart"].dt == START


def test_to_plain_text_keeps_bullets_and_drops_rules():
    md = "*Morning:*\n* **Lunch:** pasta\n\n---\n\n## Evening\n- walk"
    assert to_plain_text(md) == "Morning:\n- Lunch: pasta\n\nEvening\n- walk"


def test_math_like_asterisks_are_left_alone():
    assert to_plain_text("2*3*4 = 24") == "2*3*4 = 24"


def test_every_event_has_its_own_uid():
    uids = [str(e["uid"]) for e in events(SAMPLE)]
    assert len(uids) == 3
    assert len(set(uids)) == 3
    assert all(uid.endswith("@trippilot") for uid in uids)


def test_uids_stay_the_same_when_you_download_again():
    # Re-importing the same file should update the events, not duplicate them.
    first = [str(e["uid"]) for e in events(SAMPLE)]
    again = [str(e["uid"]) for e in events(SAMPLE)]
    assert first == again


def test_uids_change_for_a_different_start_date_or_plan():
    base = [str(e["uid"]) for e in events(SAMPLE)]
    moved = [str(e["uid"]) for e in events(SAMPLE, date(2027, 1, 5))]
    edited = [str(e["uid"]) for e in events(SAMPLE + "\nExtra note.")]
    assert set(base).isdisjoint(moved)
    assert set(base).isdisjoint(edited)


def test_fallback_event_has_a_uid_too():
    (event,) = events("No day headings here, just a paragraph.")
    assert str(event["uid"]).endswith("-day0@trippilot")


def test_destination_becomes_location_and_calendar_name():
    cal = Calendar.from_ical(generate_ics_content(SAMPLE, START, "  Italy "))
    assert str(cal["x-wr-calname"]) == "Trip to Italy"
    evs = [c for c in cal.walk() if c.name == "VEVENT"]
    assert len(evs) == 3
    assert all(str(e["location"]) == "Italy" for e in evs)


def test_no_destination_means_no_location():
    cal = Calendar.from_ical(generate_ics_content(SAMPLE, START))
    assert "x-wr-calname" not in cal
    assert all("location" not in e for e in cal.walk() if e.name == "VEVENT")


def test_destination_does_not_change_the_uids():
    # Same trip downloaded with and without a destination still updates the same events
    with_place = [str(e["uid"]) for e in Calendar.from_ical(generate_ics_content(SAMPLE, START, "Italy")).walk() if e.name == "VEVENT"]
    without = [str(e["uid"]) for e in events(SAMPLE)]
    assert with_place == without


def test_file_name_comes_from_the_destination():
    assert ics_file_name("Italy") == "italy-trip.ics"
    assert ics_file_name("Québec City") == "quebec-city-trip.ics"
    assert ics_file_name("  New York, NY!  ") == "new-york-ny-trip.ics"
    assert ics_file_name("") == "travel_itinerary.ics"
    assert ics_file_name("東京") == "travel_itinerary.ics"
