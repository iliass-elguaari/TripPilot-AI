# ✈️ TripPilot AI

[![Featured in #BuiltWithSerpApi](https://img.shields.io/badge/%E2%98%85_Featured_in-%23BuiltWithSerpApi-4F46E5?style=for-the-badge)](https://serpapi.github.io/BuiltWithSerpApi/projects/trippilot-ai/)

**▶ [Watch the demo video](https://youtu.be/IcvbpsOCr38)** · **[Try the live app](https://trippilot-ai-meepsrhytfe9nnb2q2rabr.streamlit.app/)** (click "View sample itinerary", no API keys needed) · **[See my portfolio](https://iliass-elguaari.github.io)**

*Extended from an open-source AI travel planner: I added budget levels and travel styles, deployed it, fixed the vanishing-itinerary and calendar start-date bugs, and added the no-keys sample itinerary.*

## 📸 Preview
![alt text](image.png)

TripPilot AI is an AI-powered travel planning application that researches destinations and creates personalized multi-day itineraries based on a traveler's budget, travel style, destination, and trip duration.

## 🚀 Features

- 🌍 Destination-based travel research
- 📅 Personalized multi-day itineraries
- 💰 Budget preferences: Budget, Moderate, or Luxury
- 🌴 Travel styles including Adventure, Relaxing, Food & Culture, Nightlife, and Family
- 🔎 Live destination research using SerpAPI
- 🤖 AI-powered itinerary generation
- 🍽️ Restaurant, attraction, and accommodation recommendations
- 📆 Export itinerary as an `.ics` calendar file, one event per day. Every event has a stable ID, so importing the same trip again updates it instead of doubling it. Each event has the destination as its location, and the file is named after the trip (`italy-trip.ics`)
- 🗓️ Plans around your actual trip dates (season, weekday closures)

## 🛠️ Technologies

- Python
- Streamlit
- OpenAI API
- SerpAPI
- Agno
- iCalendar

## 🧠 How It Works

1. The user enters a destination and trip duration.
2. The user chooses a budget level and travel style.
3. A research agent gathers relevant destination information.
4. The research is passed to an AI planning agent.
5. TripPilot AI generates a personalized day-by-day itinerary.
6. The itinerary can be exported to a calendar file.

## ▶️ Running Locally

Install the dependencies:

```bash
pip install -r requirements.txt
```

Start the app:

```bash
streamlit run travel_agent.py
```

Add your OpenAI and SerpAPI keys in the sidebar, or click "View sample itinerary" to see a real output without keys.

## 🧪 Tests

The calendar export lives in `itinerary_calendar.py` (no Streamlit needed), so it has its own tests: one event per "Day N" heading with the heading as the title, consecutive dates, no markdown in the descriptions, no fake days from a "Day 3" mentioned mid-sentence, a unique UID on every event that stays the same if you download the same trip again, the destination as every event's location, and a file name made from the destination (`Québec City` becomes `quebec-city-trip.ics`).

```bash
pip install icalendar pytest
python -m pytest
```

The prompts live in `trip_prompts.py` and are tested too. The planner is told the exact `## Day N: title` heading format, and a test checks that format is one the calendar export can read, so changing the prompt can't quietly turn the calendar into a single event. Both agents also get the real trip dates (e.g. `Thu Dec 10, 2026 to Wed Dec 16, 2026`), so they can plan around weekday closures and the season.

They also run on GitHub Actions on every push.
