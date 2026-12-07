
import requests
from datetime import date, timedelta

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"

INDIA_STATES = [
    "Andaman and Nicobar Islands", "Andhra Pradesh",
    "Arunachal Pradesh", "Assam", "Bihar", "Chandigarh",
    "Chhattisgarh", "Dadra and Nagar Haveli and Daman and Diu",
    "Delhi", "Goa", "Gujarat", "Haryana", "Himachal Pradesh",
    "Jammu and Kashmir", "Jharkhand", "Karnataka", "Kerala",
    "Ladakh", "Lakshadweep", "Madhya Pradesh", "Maharashtra",
    "Manipur", "Meghalaya", "Mizoram", "Nagaland", "Odisha",
    "Puducherry", "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu",
    "Telangana", "Tripura", "Uttar Pradesh", "Uttarakhand",
    "West Bengal"
]


def get_states_by_country(country_code="IN"):
    if country_code.upper() != "IN":
        return []

    return [{"name": state, "iso2": state} for state in INDIA_STATES]


def search_city(city):
    if not city or not city.strip():
        return []

    city = city.strip()
    search_names = [city]

    if city.lower() in ["arni", "arani"]:
        search_names = ["Arani", "Arni"]

    locations = []

    for search_name in search_names:
        try:
            response = requests.get(
                GEOCODING_URL,
                params={
                    "name": search_name,
                    "count": 100,
                    "language": "en",
                    "format": "json",
                    "countryCode": "IN"
                },
                timeout=20
            )

            response.raise_for_status()
            results = response.json().get("results", [])

            for place in results:
                if place.get("country_code", "").upper() != "IN":
                    continue

                region = place.get("admin1") or ""
                district = place.get("admin2") or place.get("admin3") or ""

                if search_name.lower() in ["arni", "arani"]:
                    if region.lower() != "tamil nadu":
                        continue

                    if district and "tiruvannamalai" not in district.lower():
                        continue

                city_name = place.get("name", search_name)

                location = {
                    "name": city_name,
                    "admin1": region,
                    "admin2": district,
                    "city": city_name,
                    "district": district,
                    "region": region,
                    "country": "India",
                    "country_code": "IN",
                    "latitude": place.get("latitude"),
                    "longitude": place.get("longitude"),
                    "timezone": place.get("timezone") or "Asia/Kolkata"
                }

                if not any(
                    item["latitude"] == location["latitude"]
                    and item["longitude"] == location["longitude"]
                    for item in locations
                ):
                    locations.append(location)

        except requests.RequestException as error:
            print("City search error:", error)

    if city.lower() in ["arni", "arani"]:
        locations.sort(
            key=lambda item: (
                "tiruvannamalai" not in item["district"].lower(),
                item["name"].lower() not in ["arani", "arni"]
            )
        )

    return locations


def get_city_locations(
    city_name,
    state_name=None,
    country_name="India",
    country_code="IN"
):
    if country_code.upper() != "IN":
        return []

    locations = search_city(city_name)

    if state_name:
        locations = [
            place for place in locations
            if place["region"].strip().lower() == state_name.strip().lower()
        ]

    return locations


def get_location_details(place):
    return {
        "city": place.get("city", place.get("name", "Unknown")),
        "district": place.get("district", place.get("admin2", "Not available")),
        "region": place.get("region", place.get("admin1", "Not available")),
        "country": "India",
        "latitude": place.get("latitude"),
        "longitude": place.get("longitude"),
        "timezone": place.get("timezone", "Asia/Kolkata")
    }


def get_weather_by_coordinates(latitude, longitude):
    """Get live current weather, hourly data and 7-day forecast."""

    try:
        response = requests.get(
            FORECAST_URL,
            params={
                "latitude": latitude,
                "longitude": longitude,

                "current": (
                    "temperature_2m,"
                    "relative_humidity_2m,"
                    "apparent_temperature,"
                    "precipitation,"
                    "rain,"
                    "showers,"
                    "snowfall,"
                    "weather_code,"
                    "wind_speed_10m,"
                    "wind_direction_10m,"
                    "is_day"
                ),

                "hourly": (
                    "temperature_2m,"
                    "relative_humidity_2m,"
                    "precipitation_probability,"
                    "precipitation,"
                    "rain,"
                    "showers,"
                    "weather_code,"
                    "is_day"
                ),

                "daily": (
                    "weather_code,"
                    "temperature_2m_max,"
                    "temperature_2m_min,"
                    "precipitation_sum,"
                    "rain_sum,"
                    "precipitation_probability_max"
                ),

                "timezone": "auto",
                "forecast_days": 7
            },
            timeout=30
        )

        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        print("Weather API error:", error)
        return None


def get_historical_weather(latitude, longitude):
    """Get previous 7 complete days of historical weather."""

    end_date = date.today() - timedelta(days=1)
    start_date = end_date - timedelta(days=6)

    try:
        response = requests.get(
            ARCHIVE_URL,
            params={
                "latitude": latitude,
                "longitude": longitude,
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat(),

                "hourly": (
                    "temperature_2m,"
                    "relative_humidity_2m,"
                    "precipitation,"
                    "rain"
                ),

                "daily": (
                    "temperature_2m_max,"
                    "temperature_2m_min,"
                    "precipitation_sum,"
                    "rain_sum"
                ),

                "timezone": "auto"
            },
            timeout=30
        )

        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        print("Historical weather API error:", error)
        return None
