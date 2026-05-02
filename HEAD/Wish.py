import datetime
import random
import psutil
import requests  # Make sure to run: pip install requests


def get_weather():
    """Fetches real-time temperature for Bhubaneswar, Odisha."""
    try:
        # Bhubneswar Coordinates
        lat, lan = 20.2961, 85.8245  # Bhubaneswar
        url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lan}&current_weather=true"

        response = requests.get(url, timeout=5).json()
        temp = response['current_weather']['temperature']
        return f"The current temperature in Bhubaneswar is {temp}°C."
    except Exception:
        # Fallback if internet is down or API fails
        return "I'm currently unable to fetch the weather report, Sir."


def get_advanced_wish():
    """Generates a dynamic, time-aware greeting with weather and random flair."""
    hour = datetime.datetime.now().hour
    current_time = datetime.datetime.now().strftime("%I:%M %p")
    today_date = datetime.date.today().strftime("%B %d, %Y")

    # Fetch live weather
    weather_info = get_weather()

    # 1. Determine the Time Block
    if 5 <= hour < 12:
        period = "morning"
        wish = "Good morning"
    elif 12 <= hour < 17:
        period = "afternoon"
        wish = "Good afternoon"
    elif 17 <= hour < 21:
        period = "evening"
        wish = "Good evening"
    else:
        period = "night"
        wish = "Good night"

    # 2. Random Phrases for each period
    phrases = {
        "morning": [
            "Have a wonderful and productive day, Sir.",
            "The sun is up, and your code is waiting. Let's conquer the day.",
            "Ready to build something legendary this morning?"
        ],
        "afternoon": [
            "Ace the afternoon, Sir! Stay hydrated and focused.",
            "The day is halfway through. Let's keep the momentum going.",
            "Mid-day systems check complete. I'm ready when you are."
        ],
        "evening": [
            "I hope your day has been successful so far.",
            "The evening looks promising for some deep-focus work, Sir.",
            "Systems are cooling down, but I'm still at 100% for you."
        ],
        "night": [
            "Ready for a late-night coding session, Mr. Ashish?",
            "The world is quiet, the perfect time for innovation.",
            "Late hours produce the best logic. Let's begin."
        ]
    }

    selected_phrase = random.choice(phrases[period])

    # 3. Combine into a full report
    # We add the weather_info right after the random phrase
    full_wish = f"{wish}, Sir. {selected_phrase} {weather_info} It is currently {current_time} on {today_date}."
    return full_wish


def get_system_report():
    """Quick health check for the greeting."""
    battery = psutil.sensors_battery()
    percent = battery.percent if battery else "Unknown"
    return f"System power is at {percent} percent."