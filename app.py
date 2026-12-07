
import streamlit as st
from pathlib import Path

from weather_api import get_weather_by_coordinates
from weather_theme import apply_weather_theme

# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="Weather Analytics | India",
    page_icon="🌦️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

BASE_DIR = Path(__file__).parent
with open("style.css", "r", encoding="utf-8") as f:
    st.markdown(
        f"<style>{f.read()}</style>",
        unsafe_allow_html=True
    )

# ---------------- GET SELECTED LOCATION ----------------

place = st.session_state.get("selected_place")
weather_data = None

if place:
    latitude = place.get("latitude")
    longitude = place.get("longitude")

    if latitude is not None and longitude is not None:
        cache_key = f"{latitude}_{longitude}"

        if st.session_state.get("theme_weather_key") != cache_key:
            st.session_state.pop("theme_weather_data", None)
            st.session_state.pop("theme_weather_key", None)

        if "theme_weather_data" not in st.session_state:
            try:
                with st.spinner("Loading live weather..."):
                    weather_data = get_weather_by_coordinates(
                        latitude,
                        longitude
                    )

                if weather_data:
                    st.session_state["theme_weather_data"] = weather_data
                    st.session_state["theme_weather_key"] = cache_key

            except Exception:
                weather_data = None

        weather_data = st.session_state.get("theme_weather_data")


# ---------------- APPLY WEATHER THEME ----------------

if weather_data:
    current = weather_data.get("current") or {}
    weather_code = current.get("weather_code")
    is_day = current.get("is_day", 1)

    if weather_code is not None:
        apply_weather_theme(
            weather_code=int(weather_code),
            is_day=int(is_day)
        )

# ---------------- APPLY WEATHER THEME ----------------

if weather_data:
    current = weather_data.get("current", {})
    weather_code = current.get("weather_code")
    is_day = current.get("is_day", 1)

    if weather_code is not None:
        apply_weather_theme(
            weather_code=int(weather_code),
            is_day=int(is_day)
        )

# ---------------- DEFINE PAGES ----------------

home = st.Page(
    "pages/home.py",
    title="Home",
    icon="🏠",
    default=True
)

search = st.Page(
    "pages/search.py",
    title="Search",
    icon="🔍"
)

current = st.Page(
    "pages/current_weather.py",
    title="Current Weather",
    icon="🌤️"
)

forecast = st.Page(
    "pages/forecast.py",
    title="Forecast",
    icon="📅"
)

analytics = st.Page(
    "pages/analytics.py",
    title="Analytics",
    icon="📊"
)

weather_map = st.Page(
    "pages/weather_map.py",
    title="Map",
    icon="🗺️"
)

# ---------------- TOP NAVIGATION ----------------

pages = {
    "WEATHER": [
        home,
        search,
        current,
        forecast
    ],
    "INSIGHTS": [
        analytics,
        weather_map
    ]
}

navigation = st.navigation(
    pages,
    position="top"
)

# ---------------- HIDE BOTTOM NAVIGATION ----------------

st.markdown("""
<style>
[data-testid="stBottom"],
[data-testid="stBottomBlockContainer"] {
    display: none !important;
}
</style>
""", unsafe_allow_html=True)

# ---------------- RUN APPLICATION ----------------

navigation.run()
