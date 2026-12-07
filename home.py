
import streamlit as st
from weather_api import search_city, get_weather_by_coordinates



# ---------------- WEATHER DATA ----------------

@st.cache_data(ttl=600)
def load_current_weather(latitude, longitude):
    try:
        return get_weather_by_coordinates(latitude, longitude)
    except Exception:
        return None


selected_place = st.session_state.get("selected_place")
current_data = None
hero_temperature = "--°"
hero_caption = "Search a city to see live weather"

if selected_place:
    current_data = load_current_weather(
        selected_place["latitude"],
        selected_place["longitude"]
    )

    if current_data:
        current = current_data.get("current") or {}
        temperature = current.get("temperature_2m")

        if temperature is not None:
            hero_temperature = f"{round(temperature)}°"

        city_name = (
            selected_place.get("city")
            or selected_place.get("name")
            or "Selected location"
        )
        hero_caption = f"Live weather in {city_name}"


# ---------------- PAGE HEADER ----------------

st.html(f"""
<div class="hero">
    <div class="hero-content">
        <p class="eyebrow">REAL-TIME WEATHER INTELLIGENCE</p>
        <h1>Weather, <span>Beyond</span><br>the Forecast.</h1>
        <p class="hero-description">
            Explore live weather conditions, rainfall patterns,
            forecasts and climate insights across India.
        </p>
    </div>

    <div class="weather-art">
        <div class="sun"></div>
        <div class="cloud cloud-one"></div>
        <div class="cloud cloud-two"></div>
        <div class="hero-temperature">{hero_temperature}</div>
        <div class="hero-caption">{hero_caption}</div>
    </div>
</div>
""")


# ---------------- HERO QUICK LINKS ----------------

tag1, tag2, tag3 = st.columns(3)

with tag1:
    if st.button("☀️ Live Weather", use_container_width=True):
        if st.session_state.get("selected_place"):
            st.switch_page("pages/current_weather.py")
        else:
            st.warning("Please search and select a city first.")

with tag2:
    if st.button("🌧️ Rainfall Insights", use_container_width=True):
        if st.session_state.get("selected_place"):
            st.switch_page("pages/analytics.py")
        else:
            st.warning("Please search and select a city first.")

with tag3:
    if st.button("📊 Smart Analytics", use_container_width=True):
        if st.session_state.get("selected_place"):
            st.switch_page("pages/analytics.py")
        else:
            st.warning("Please search and select a city first.")


# ---------------- CITY SEARCH ----------------

st.markdown("---")
st.markdown("## 🔍 Discover Your City")
st.write("Search for any location across India.")

city = st.text_input(
    "Search Location",
    placeholder="Example: Arani, Chennai, Bengaluru...",
    key="home_city_search"
)

if st.button(
    "🔍 Search Weather",
    type="primary",
    use_container_width=True,
    key="home_search_button"
):
    if not city.strip():
        st.warning("Please enter a city name.")
    else:
        st.session_state["home_search_results"] = []
        st.session_state["selected_place"] = None

        with st.spinner("Finding your location..."):
            try:
                results = search_city(city.strip())
                st.session_state["home_search_results"] = results

                if results:
                    st.success(f"{len(results)} location(s) found!")
                else:
                    st.warning("No matching Indian location found.")

            except Exception as error:
                st.error(f"Search failed: {error}")


# ---------------- LOCATION SELECTION ----------------

results = st.session_state.get("home_search_results", [])

if results:
    labels = []

    for place in results:
        city_name = place.get("city") or place.get("name") or "Unknown"
        district = place.get("district") or place.get("admin2") or ""
        state = place.get("region") or place.get("admin1") or "India"

        if district:
            label = f"{city_name}, {district}, {state}, India"
        else:
            label = f"{city_name}, {state}, India"

        labels.append(label)

    selected_index = st.selectbox(
        "📍 Select your location",
        range(len(results)),
        format_func=lambda index: labels[index],
        key="home_location_select"
    )

    selected = results[selected_index]

    st.info(
        f"📍 {labels[selected_index]}\n\n"
        f"Latitude: {selected.get('latitude')} | "
        f"Longitude: {selected.get('longitude')}"
    )

    previous_place = st.session_state.get("selected_place")

    if (
        not previous_place
        or previous_place.get("latitude") != selected.get("latitude")
        or previous_place.get("longitude") != selected.get("longitude")
    ):
        st.session_state["selected_place"] = selected
        st.rerun()

    if st.button(
        "Explore This Location →",
        type="primary",
        use_container_width=True,
        key="home_explore_button"
    ):
        st.switch_page("pages/current_weather.py")


# ---------------- WEATHER FEATURES ----------------

st.markdown("---")
st.markdown("## Explore Your Weather")

col1, col2, col3 = st.columns(3)

with col1:
    st.html("""
    <div class="feature-card">
        <div class="feature-icon">🌤️</div>
        <h3>Current Weather</h3>
        <p>Explore live weather conditions.</p>
    </div>
    """)

    if st.button("View Current Weather →", key="home_current",
                 use_container_width=True):
        if st.session_state.get("selected_place"):
            st.switch_page("pages/current_weather.py")
        else:
            st.warning("Please search and select a city first.")

with col2:
    st.html("""
    <div class="feature-card">
        <div class="feature-icon">📅</div>
        <h3>Weather Forecast</h3>
        <p>Explore hourly and seven-day forecasts.</p>
    </div>
    """)

    if st.button("View Forecast →", key="home_forecast",
                 use_container_width=True):
        if st.session_state.get("selected_place"):
            st.switch_page("pages/forecast.py")
        else:
            st.warning("Please search and select a city first.")

with col3:
    st.html("""
    <div class="feature-card">
        <div class="feature-icon">📊</div>
        <h3>Weather Analytics</h3>
        <p>Understand temperature and rainfall trends.</p>
    </div>
    """)

    if st.button("View Analytics →", key="home_analytics",
                 use_container_width=True):
        if st.session_state.get("selected_place"):
            st.switch_page("pages/analytics.py")
        else:
            st.warning("Please search and select a city first.")


# ---------------- FOOTER ----------------

st.html("""
<div class="home-footer">
    REAL-TIME WEATHER ANALYTICS · INDIA
</div>
""")

