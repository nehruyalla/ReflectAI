import geocoder
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

# Configure a reusable session with retries for external services
def create_robust_session():
    """
    Creates a requests session with retry logic.
    
    Configured to retry 3 times on specific status codes (5xx, 429) and connection errors.

    Returns:
        requests.Session: The configured session object.
    """
    session = requests.Session()
    retry_strategy = Retry(
        total=3,  # Total number of retries
        backoff_factor=1,  # Wait 1s, 2s, 4s between retries
        status_forcelist=[429, 500, 502, 503, 504],  # Status codes to retry on
        allowed_methods=["GET"],
        # Specifically handle connection errors which include ConnectionResetError
        raise_on_status=False
    )
    adapter = HTTPAdapter(max_retries=retry_strategy)
    session.mount("http://", adapter)
    session.mount("https://", adapter)
    return session

robust_session = create_robust_session()

def get_life_phase(current_hour: int, weekday: int) -> str:
    """
    Maps current time and day to a 'Life Phase' string.

    Args:
        current_hour (int): The hour of the day (0-23).
        weekday (int): The day of the week (0=Monday, 6=Sunday).

    Returns:
        str: A descriptive phase name (e.g., "Monday Morning Rush", "Deep Work").
    """
    if weekday == 0 and 6 <= current_hour < 10:
        return "Monday Morning Rush"
    if weekday == 4 and 17 <= current_hour < 22:
        return "Friday Night Unwind"
    if weekday == 6 and 8 <= current_hour < 12:
        return "Sunday Reset"
    if weekday == 6 and 18 <= current_hour < 23:
        return "Sunday Scaries"
    
    if 5 <= current_hour < 12:
        return "Morning Routine"
    elif 12 <= current_hour < 17:
        return "Deep Work / Afternoon"
    elif 17 <= current_hour < 21:
        return "Evening Wind Down"
    else:
        return "Late Night Thoughts"

def get_env_signals() -> dict:
    """
    Fetches environmental context signals.
    
    Includes:
    - Time and Lifes Phase
    - IP-based Geolocation
    - Weather Data (via Open-Meteo)

    Returns:
        dict: A dictionary containing location, weather, temp, time, life_phase.
    """
    signals = {
        "location": "Unknown",
        "weather": "Unknown",
        "temperature": "Unknown",
        "time_of_day": "Unknown",
        "life_phase": "Unknown",
        "timestamp": datetime.now().isoformat()
    }

    try:
        # Time context
        now = datetime.now()
        signals["time_of_day"] = now.strftime("%H:%M")
        signals["life_phase"] = get_life_phase(now.hour, now.weekday())

        # IP-based location
        g = geocoder.ip('me')
        if g.ok:
            signals["location"] = f"{g.city}, {g.country}"
            lat, lng = g.latlng
            
            # Open-Meteo Weather
            # https://open-meteo.com/en/docs
            url = "https://api.open-meteo.com/v1/forecast"
            params = {
                "latitude": lat,
                "longitude": lng,
                "current": ["temperature_2m", "weather_code"]
            }
            
            response = robust_session.get(url, params=params, timeout=5)
            if response.status_code == 200:
                data = response.json()
                current = data.get("current", {})
                signals["temperature"] = f"{current.get('temperature_2m', '?')}°C"
                # Simple weather code mapping could be added here, keeping it raw for now
                signals["weather_code"] = current.get("weather_code", 0)
                signals["weather"] = "Available" # Placeholder for code mapping
        
    except Exception as e:
        logger.exception(f"Error fetching signals: {e}")
        # Fail gracefully, return what we have
    
    return signals
