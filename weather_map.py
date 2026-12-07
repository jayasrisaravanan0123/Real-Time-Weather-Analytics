
import streamlit as st
import folium
import requests
import html
from datetime import datetime, timezone
from streamlit_folium import st_folium
from weather_api import get_weather_by_coordinates


# ---------------- PAGE HEADER ----------------

st.markdown("""
<div class="section-heading">🗺️ Interactive Weather Radar</div>
<p style="color:#bfdbfe;">
Explore rainfall radar and live weather at your selected location.
</p>
""", unsafe_allow_html=True)


# ---------------- SELECTED LOCATION ----------------

place = st.session_state.get("selected_place")

if not place:
    st.info("Please search and select a city first.")
    st.stop()

latitude = float(place["latitude"])
longitude = float(place["longitude"])

city_name = (
    place.get("city")
    or place.get("name")
    or "Selected Location"
)

state_name = (
    place.get("region")
    or place.get("admin1")
    or "India"
)


# ---------------- WEATHER CONDITION ----------------

def get_weather_info(code, is_day):

    if code == 0:
        return ("☀️" if is_day else "🌙"), "Clear Sky"
    elif code in [1, 2]:
        return "🌤️", "Partly Cloudy"
    elif code == 3:
        return "☁️", "Overcast"
    elif code in [45, 48]:
        return "🌫️", "Fog"
    elif code in [51, 53, 55, 56, 57]:
        return "🌦️", "Drizzle"
    elif code in [61, 63, 65, 66, 67]:
        return "🌧️", "Rain"
    elif code in [71, 73, 75, 77]:
        return "❄️", "Snow"
    elif code in [80, 81, 82]:
        return "🌧️", "Rain Showers"
    elif code in [85, 86]:
        return "🌨️", "Snow Showers"
    elif code in [95, 96, 99]:
        return "⛈️", "Thunderstorm"

    return "🌡️", "Condition Unavailable"


# ---------------- FETCH CURRENT WEATHER ----------------

with st.spinner("Loading current weather..."):
    try:
        weather_data = get_weather_by_coordinates(
            latitude,
            longitude
        )
    except Exception:
        weather_data = None

if not isinstance(weather_data, dict):
    st.error("Unable to load current weather. Please try again.")
    st.stop()

current = weather_data.get("current") or {}

temperature = current.get("temperature_2m")
weather_code = current.get("weather_code")
is_day = current.get("is_day", 1)

if weather_code is not None:
    weather_icon, condition = get_weather_info(
        int(weather_code),
        bool(is_day)
    )
else:
    weather_icon, condition = "🌡️", "Condition unavailable"


# ---------------- WEATHER SUMMARY ----------------

st.markdown(f"### 📍 {city_name}, {state_name}")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Temperature",
    f"{temperature} °C" if temperature is not None else "N/A"
)

col2.metric(
    "Current Condition",
    f"{weather_icon} {condition}"
)

col3.metric(
    "Wind Speed",
    f"{current.get('wind_speed_10m', 'N/A')} km/h"
)


# ---------------- RAINVIEWER RADAR DATA ----------------

@st.cache_data(ttl=300)
def get_radar_frames():

    url = "https://api.rainviewer.com/public/weather-maps.json"

    response = requests.get(url, timeout=20)
    response.raise_for_status()

    data = response.json()

    host = data.get("host")
    frames = data.get("radar", {}).get("past", [])

    if not host or not frames:
        return None, []

    return host, frames


st.markdown("---")
st.markdown("### 🌧️ Rainfall Radar")

try:
    with st.spinner("Loading rainfall radar..."):
        radar_host, radar_frames = get_radar_frames()

except Exception as error:
    radar_host, radar_frames = None, []
    st.warning(f"Radar data is temporarily unavailable: {error}")


if radar_host and radar_frames:

    # Latest radar frame is last in the official timeline
    frame_labels = []

    for frame in radar_frames:
        frame_time = datetime.fromtimestamp(
            frame["time"],
            tz=timezone.utc
        )

        frame_labels.append(
            frame_time.strftime("%d %b %Y · %I:%M %p UTC")
        )

    selected_frame_index = st.select_slider(
        "Radar Timeline",
        options=list(range(len(radar_frames))),
        value=len(radar_frames) - 1,
        format_func=lambda index: frame_labels[index]
    )

    selected_frame = radar_frames[selected_frame_index]

    radar_tile_url = (
        f"{radar_host}{selected_frame['path']}"
        f"/256/{{z}}/{{x}}/{{y}}/2/1_1.png"
    )

    st.caption(
        "Selected radar frame: "
        + frame_labels[selected_frame_index]
    )

else:
    radar_tile_url = None
    st.warning(
        "Rain radar frames are not currently available. "
        "The location map can still be viewed."
    )


# ---------------- BUILD MAP ----------------

weather_map = folium.Map(
    location=[latitude, longitude],
    zoom_start=7,
    tiles=None,
    control_scale=True
)

# Base map
folium.TileLayer(
    tiles="OpenStreetMap",
    name="Street Map",
    control=True
).add_to(weather_map)

# Radar overlay
if radar_tile_url:

    folium.TileLayer(
        tiles=radar_tile_url,
        attr='Weather radar © <a href="https://www.rainviewer.com/">RainViewer</a>',
        name="🌧️ Rain Radar",
        overlay=True,
        control=True,
        opacity=0.70,
        max_zoom=18
    ).add_to(weather_map)


# ---------------- SELECTED CITY MARKER ----------------

safe_city = html.escape(str(city_name))
safe_state = html.escape(str(state_name))

marker_html = f"""
<div style="
    background: white;
    border: 3px solid #2563eb;
    border-radius: 50%;
    width: 55px;
    height: 55px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 29px;
    box-shadow: 0 3px 12px rgba(0,0,0,0.3);
">
    {weather_icon}
</div>
"""

weather_marker = folium.DivIcon(
    html=marker_html,
    icon_size=(55, 55),
    icon_anchor=(27, 27)
)

folium.Marker(
    location=[latitude, longitude],
    tooltip=f"{safe_city} - {condition}",
    popup=folium.Popup(
        f"""
        <b>{safe_city}, {safe_state}</b><br>
        {weather_icon} {condition}<br>
        Temperature: {temperature if temperature is not None else 'N/A'} °C
        """,
        max_width=250
    ),
    icon=weather_marker
).add_to(weather_map)


# Selected location circle
folium.Circle(
    location=[latitude, longitude],
    radius=1500,
    color="#06b6d4",
    fill=True,
    fill_color="#06b6d4",
    fill_opacity=0.10
).add_to(weather_map)


# Map controls
folium.LayerControl(
    collapsed=False
).add_to(weather_map)


# ---------------- DISPLAY MAP ----------------

st_folium(
    weather_map,
    use_container_width=True,
    height=560,
    returned_objects=[]
)

st.caption(
    "Radar imagery: RainViewer. "
    "Radar frames show recent precipitation observations, "
    "not guaranteed future rainfall."
)

st.caption(
    "Note: Transparent radar areas may indicate unavailable "
    "radar coverage or no detected precipitation. "
    "They should not automatically be interpreted as dry weather."
)
