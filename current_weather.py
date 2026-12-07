
import streamlit as st
from weather_api import get_weather_by_coordinates

st.markdown("""
<div class="section-heading">🌤️ Current Weather</div>
<p style="color:#bfdbfe;">
Live weather conditions for your selected location.
</p>
""", unsafe_allow_html=True)

place = st.session_state.get("selected_place")

if not place:
    st.info("Please select a city first from the Search page.")
    st.stop()

st.markdown(f"### 📍 {place.get('name', 'Selected Location')}, {place.get('admin1', 'India')}")

if st.button("🔄 Refresh Weather"):
    st.session_state.pop("current_weather_data", None)

if "current_weather_data" not in st.session_state:
    with st.spinner("Getting live weather data..."):
        try:
            data = get_weather_by_coordinates(
                place["latitude"],
                place["longitude"]
            )
            st.session_state["current_weather_data"] = data
        except Exception as e:
            st.error(f"Unable to load weather: {e}")
            st.stop()

data = st.session_state["current_weather_data"]
current = data.get("current", data)

temperature = current.get("temperature_2m")
humidity = current.get("relative_humidity_2m")
feels_like = current.get("apparent_temperature")
rain = current.get("rain")
precipitation = current.get("precipitation")
wind = current.get("wind_speed_10m")
weather_code = current.get("weather_code")

conditions = {
    0: ("☀️", "Clear Sky"),
    1: ("🌤️", "Mainly Clear"),
    2: ("⛅", "Partly Cloudy"),
    3: ("☁️", "Overcast"),
    45: ("🌫️", "Fog"),
    48: ("🌫️", "Depositing Fog"),
    51: ("🌦️", "Light Drizzle"),
    53: ("🌦️", "Moderate Drizzle"),
    55: ("🌧️", "Dense Drizzle"),
    61: ("🌦️", "Slight Rain"),
    63: ("🌧️", "Moderate Rain"),
    65: ("🌧️", "Heavy Rain"),
    80: ("🌦️", "Slight Rain Showers"),
    81: ("🌧️", "Moderate Rain Showers"),
    82: ("⛈️", "Violent Rain Showers"),
    95: ("⛈️", "Thunderstorm"),
    96: ("⛈️", "Thunderstorm with Hail"),
    99: ("⛈️", "Heavy Thunderstorm")
}

icon, description = conditions.get(
    weather_code,
    ("🌡️", "Weather condition unavailable")
)

st.markdown(f"""
<div class="hero">
    <div class="hero-content">
        <p class="eyebrow">LIVE WEATHER CONDITION</p>
        <h1>{icon} {temperature if temperature is not None else '--'}°C</h1>
        <h3 style="color:white;">{description}</h3>
        <p class="hero-description">
            Feels like {feels_like if feels_like is not None else '--'}°C
        </p>
    </div>
</div>
""", unsafe_allow_html=True)

st.markdown("### Weather Details")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "🌡️ Temperature",
    f"{temperature} °C" if temperature is not None else "N/A"
)

col2.metric(
    "💧 Humidity",
    f"{humidity} %" if humidity is not None else "N/A"
)

col3.metric(
    "🌧️ Rainfall",
    f"{rain} mm" if rain is not None else "N/A"
)

col4.metric(
    "💨 Wind Speed",
    f"{wind} km/h" if wind is not None else "N/A"
)

st.caption(
    f"Precipitation: {precipitation} mm"
    if precipitation is not None
    else "Precipitation data unavailable."
)

st.caption("Weather data provided by Open-Meteo.")

