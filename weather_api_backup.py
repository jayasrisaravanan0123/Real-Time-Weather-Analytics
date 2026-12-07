

import os
import requests
import unicodedata
from datetime import date, timedelta
from dotenv import load_dotenv

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

load_dotenv()

CSC_API_KEY = os.getenv("CSC_API_KEY")
CSC_BASE_URL = "https://api.countrystatecity.in/v1"

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"
HISTORY_URL = "https://archive-api.open-meteo.com/v1/archive"


# --------------------------------------------------
# COMMON TEXT NORMALIZATION
# --------------------------------------------------

def normalize_name(name):
    """Normalize names for case-insensitive comparison."""

    if not name:
        return ""

    name = unicodedata.normalize("NFKD", str(name))
    name = "".join(
        char for char in name
        if not unicodedata.combining(char)
    )

    return " ".join(name.casefold().strip().split())


# --------------------------------------------------
# COUNTRY STATE CITY API REQUEST
# --------------------------------------------------

def csc_request(endpoint):

    if not CSC_API_KEY:
        raise ValueError(
            "CSC_API_KEY missing. Check your .env file."
        )

    url = f"{CSC_BASE_URL}/{endpoint}"

    headers = {
        "X-CSCAPI-KEY": CSC_API_KEY
    }

    response = requests.get(
        url,
        headers=headers,
        timeout=20
    )

    response.raise_for_status()

    return response.json()


# --------------------------------------------------
# GET ALL COUNTRIES
# --------------------------------------------------

def get_countries():

    try:
        countries = csc_request("countries")

        return sorted(
            countries,
            key=lambda item: item.get("name", "").lower()
        )

    except (requests.RequestException, ValueError) as error:
        print("Country Error:", error)
        return []


# --------------------------------------------------
# GET STATES / PROVINCES BY COUNTRY
# --------------------------------------------------

def get_states_by_country(country_code):

    if not country_code:
        return []

    try:
        states = csc_request(
            f"countries/{country_code}/states"
        )

        return sorted(
            states,
            key=lambda item: item.get("name", "").lower()
        )

    except (requests.RequestException, ValueError) as error:
        print("State Error:", error)
        return []


# --------------------------------------------------
# GET CITIES BY STATE
# --------------------------------------------------

def get_cities_by_state(country_code, state_code):

    if not country_code or not state_code:
        return []

    try:
        cities = csc_request(
            f"countries/{country_code}/states/{state_code}/cities"
        )

        return sorted(
            cities,
            key=lambda item: item.get("name", "").lower()
        )

    except (requests.RequestException, ValueError) as error:
        print("City Error:", error)
        return []


# --------------------------------------------------
# GET CITY COORDINATES AND ADMINISTRATIVE DETAILS
# --------------------------------------------------

def get_city_locations(
    city_name,
    state_name,
    country_name,
    country_code
):

    if not all([
        city_name,
        state_name,
        country_code
    ]):
        return []

    params = {
        "name": city_name.strip(),
        "count": 100,
        "language": "en",
        "format": "json"
    }

    try:
        response = requests.get(
            GEOCODING_URL,
            params=params,
            timeout=20
        )

        response.raise_for_status()

        locations = response.json().get("results", [])

        # Match selected country
        country_matches = [
            place for place in locations
            if place.get("country_code", "").upper()
            == country_code.upper()
        ]

        # Match selected state / province
        state_matches = [
            place for place in country_matches
            if normalize_name(place.get("admin1"))
            == normalize_name(state_name)
        ]

        # Match exact city name to avoid unrelated results
        exact_city_matches = [
            place for place in state_matches
            if normalize_name(place.get("name"))
            == normalize_name(city_name)
        ]

        return exact_city_matches

    except requests.RequestException as error:
        print("Location Error:", error)
        return []


# --------------------------------------------------
# GET DISTRICT / REGION DETAILS
# --------------------------------------------------

def get_location_details(place):

    if not place:
        return {}

    return {
        "city": place.get("name", ""),
        "district": (
            place.get("admin2")
            or place.get("admin3")
            or place.get("admin4")
            or "Not available"
        ),
        "region": place.get("admin1", ""),
        "country": place.get("country", ""),
        "country_code": place.get("country_code", ""),
        "latitude": place.get("latitude"),
        "longitude": place.get("longitude"),
        "timezone": place.get("timezone", "auto")
    }


# --------------------------------------------------
# OLD CITY SEARCH (APP COMPATIBILITY)
# --------------------------------------------------

def search_city(city):

    if not city or not city.strip():
        return []

    params = {
        "name": city.strip(),
        "count": 10,
        "language": "en",
        "format": "json"
    }

    try:
        response = requests.get(
            GEOCODING_URL,
            params=params,
            timeout=15
        )

        response.raise_for_status()

        return response.json().get("results", [])

    except requests.RequestException as error:
        print("Geocoding Error:", error)
        return []


# --------------------------------------------------
# CURRENT WEATHER AND 7-DAY FORECAST
# --------------------------------------------------

def get_weather_by_coordinates(latitude, longitude):

    params = {
        "latitude": latitude,
        "longitude": longitude,

        "current": [
            "temperature_2m",
            "relative_humidity_2m",
            "apparent_temperature",
            "precipitation",
            "wind_speed_10m",
            "weather_code"
        ],

        "hourly": [
            "temperature_2m"
        ],

        "daily": [
            "temperature_2m_max",
            "temperature_2m_min",
            "weather_code"
        ],

        "forecast_days": 7,
        "timezone": "auto"
    }

    try:
        response = requests.get(
            WEATHER_URL,
            params=params,
            timeout=15
        )

        response.raise_for_status()

        return response.json()

    except requests.RequestException as error:
        print("Weather Error:", error)
        return None


# --------------------------------------------------
# HISTORICAL WEATHER ANALYSIS
# --------------------------------------------------

def get_historical_weather(latitude, longitude):

    end_date = date.today() - timedelta(days=1)
    start_date = end_date - timedelta(days=6)

    params = {
        "latitude": latitude,
        "longitude": longitude,

        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),

        "hourly": [
            "temperature_2m",
            "relative_humidity_2m",
            "precipitation"
        ],

        "daily": [
            "temperature_2m_max",
            "temperature_2m_min",
            "precipitation_sum"
        ],

        "timezone": "auto"
    }

    try:
        response = requests.get(
            HISTORY_URL,
            params=params,
            timeout=20
        )

        response.raise_for_status()

        return response.json()

    except requests.RequestException as error:
        print("Historical Weather Error:", error)
        return None
