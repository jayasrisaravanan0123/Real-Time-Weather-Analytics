
import streamlit as st
from weather_api import search_city

# ---------------- PAGE HEADING ----------------

st.markdown("""
<div class="section-heading">🔍 Discover Your City</div>
<p style="color:#bfdbfe;">
Search for any location across India and explore its weather.
</p>
""", unsafe_allow_html=True)

st.markdown("### 📍 Search Location")

# ---------------- CITY SEARCH ----------------

city = st.text_input(
    "Enter city name",
    placeholder="Example: Arani, Chennai, Bengaluru..."
)

if st.button("Search Weather", use_container_width=True):

    if not city.strip():
        st.warning("Please enter a city name.")

    else:
        with st.spinner("Finding locations across India..."):

            try:
                results = search_city(city.strip())

                st.session_state["search_results"] = results

                # Clear previous selected location
                st.session_state.pop("selected_place", None)

                # Clear previous weather data
                st.session_state.pop("theme_weather_data", None)
                st.session_state.pop("theme_weather_key", None)
                st.session_state.pop("current_weather_data", None)

                if results:
                    st.success(
                        f"{len(results)} location(s) found!"
                    )
                else:
                    st.warning(
                        "No matching Indian location found."
                    )

            except Exception as e:
                st.error(f"Search failed: {e}")

# ---------------- DISPLAY SEARCH RESULTS ----------------

results = st.session_state.get("search_results", [])

if results:

    st.markdown("### 📌 Select Your Location")

    labels = []

    for item in results:

        city_name = item.get("city", "Unknown")
        district = item.get("district", "")
        state = item.get("region", "India")

        if district:
            label = f"{city_name}, {district}, {state}, India"
        else:
            label = f"{city_name}, {state}, India"

        labels.append(label)

    selected_index = st.selectbox(
        "Available locations",
        range(len(labels)),
        format_func=lambda i: labels[i]
    )

    selected = results[selected_index]

    city_name = selected.get("city", "Unknown")
    district = selected.get("district", "")
    state = selected.get("region", "India")

    # ---------------- LOCATION DETAILS ----------------

    st.markdown(f"""
    <div class="feature-card">
        <div class="feature-icon">📍</div>
        <h3>{city_name}</h3>
        <p>District: {district or "Not available"}</p>
        <p>State: {state}</p>
        <p>Country: India</p>
        <p>Latitude: {selected.get("latitude")}</p>
        <p>Longitude: {selected.get("longitude")}</p>
    </div>
    """, unsafe_allow_html=True)

    # ---------------- SELECT LOCATION ----------------

    if st.button(
        "Explore This Location",
        type="primary",
        use_container_width=True
    ):

        st.session_state["selected_place"] = selected

        # Clear old location weather cache
        st.session_state.pop("theme_weather_data", None)
        st.session_state.pop("theme_weather_key", None)
        st.session_state.pop("current_weather_data", None)

        st.success("Location selected successfully!")

        st.info(
            "Now open Current Weather from the top navigation."
        )
