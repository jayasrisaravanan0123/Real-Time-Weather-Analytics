
import pandas as pd


def analyze_weather(weather_data):
    """
    Convert current weather into a DataFrame.
    The values represent current conditions, not historical averages.
    """
    if not weather_data or "current" not in weather_data:
        return pd.DataFrame()

    current = weather_data["current"]

    data = {
        "Temperature (°C)": current.get("temperature_2m"),
        "Humidity (%)": current.get("relative_humidity_2m"),
        "Feels Like (°C)": current.get("apparent_temperature"),
        "Precipitation (mm)": current.get("precipitation"),
        "Rain (mm)": current.get("rain"),
        "Wind Speed (km/h)": current.get("wind_speed_10m")
    }

    return pd.DataFrame([data])


def get_hourly_dataframe(weather_data):
    """Convert forecast hourly data into a DataFrame."""
    if not weather_data or "hourly" not in weather_data:
        return pd.DataFrame()

    hourly = weather_data["hourly"]

    return pd.DataFrame({
        "Time": hourly.get("time", []),
        "Temperature (°C)": hourly.get("temperature_2m", []),
        "Humidity (%)": hourly.get("relative_humidity_2m", []),
        "Rain Probability (%)": hourly.get(
            "precipitation_probability", []
        ),
        "Precipitation (mm)": hourly.get("precipitation", [])
    })


def get_daily_dataframe(weather_data):
    """Convert 7-day forecast data into a DataFrame."""
    if not weather_data or "daily" not in weather_data:
        return pd.DataFrame()

    daily = weather_data["daily"]

    return pd.DataFrame({
        "Date": daily.get("time", []),
        "Maximum Temperature (°C)": daily.get(
            "temperature_2m_max", []
        ),
        "Minimum Temperature (°C)": daily.get(
            "temperature_2m_min", []
        ),
        "Rainfall (mm)": daily.get("precipitation_sum", []),
        "Rain Probability (%)": daily.get(
            "precipitation_probability_max", []
        )
    })


def get_historical_hourly_dataframe(historical_data):
    """Convert historical hourly weather into a DataFrame."""
    if not historical_data or "hourly" not in historical_data:
        return pd.DataFrame()

    hourly = historical_data["hourly"]

    return pd.DataFrame({
        "Time": hourly.get("time", []),
        "Temperature (°C)": hourly.get("temperature_2m", []),
        "Humidity (%)": hourly.get("relative_humidity_2m", []),
        "Rainfall (mm)": hourly.get("precipitation", [])
    })


def get_historical_daily_dataframe(historical_data):
    """Convert historical daily weather into a DataFrame."""
    if not historical_data or "daily" not in historical_data:
        return pd.DataFrame()

    daily = historical_data["daily"]

    return pd.DataFrame({
        "Date": daily.get("time", []),
        "Maximum Temperature (°C)": daily.get(
            "temperature_2m_max", []
        ),
        "Minimum Temperature (°C)": daily.get(
            "temperature_2m_min", []
        ),
        "Rainfall (mm)": daily.get("precipitation_sum", [])
    })
