
import pandas as pd
import streamlit as st
import folium
import requests

from streamlit_folium import st_folium

from weather_api import (
    search_city,
    get_weather_by_coordinates,
    get_historical_weather
)

from data_analysis import analyze_weather


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Weather Analytics Dashboard",
    page_icon="🌦️",
    layout="wide"
)


# --------------------------------------------------
# LOAD CSS
# --------------------------------------------------

try:
    with open("style.css", "r", encoding="utf-8") as f:
        st.markdown(
            f"<style>{f.read()}</style>",
            unsafe_allow_html=True
        )

except FileNotFoundError:
    st.warning("style.css file not found.")


# --------------------------------------------------
# DASHBOARD TITLE
# --------------------------------------------------

st.title("🌦️ Real-Time Weather Analytics Dashboard")

st.write(
    "Analyze live weather data for different cities."
)


# --------------------------------------------------
# CITY SEARCH
# --------------------------------------------------

city = st.text_input(
    "Enter Any City Name",
    placeholder="Example: Arani, Chennai, Mumbai"
)

if st.button("Search City"):

    if city.strip():

        with st.spinner("Searching locations..."):

            locations = search_city(city)

        if locations:

            st.session_state["locations"] = locations

            st.session_state.pop("weather_data", None)
            st.session_state.pop("historical_data", None)
            st.session_state.pop("selected_city", None)
            st.session_state.pop("latitude", None)
            st.session_state.pop("longitude", None)

        else:
            st.error("No locations found. Try another city.")

    else:
        st.warning("Please enter a city name.")


# --------------------------------------------------
# LOCATION SELECTION
# --------------------------------------------------

if "locations" in st.session_state:

    locations = st.session_state["locations"]

    location_options = [
        f"{loc['name']}, {loc.get('admin1', '')}, {loc.get('country', '')}"
        for loc in locations
    ]

    selected_index = st.selectbox(
        "Select Correct Location",
        range(len(location_options)),
        format_func=lambda x: location_options[x]
    )

    if st.button("Get Weather"):

        selected_location = locations[selected_index]

        latitude = selected_location["latitude"]
        longitude = selected_location["longitude"]

        with st.spinner("Fetching weather data..."):

            weather_data = get_weather_by_coordinates(
                latitude,
                longitude
            )

            historical_data = get_historical_weather(
                latitude,
                longitude
            )

        if weather_data:

            st.session_state["weather_data"] = weather_data

            st.session_state["selected_city"] = (
                location_options[selected_index]
            )

            st.session_state["latitude"] = latitude
            st.session_state["longitude"] = longitude

            if historical_data:

                st.session_state["historical_data"] = historical_data

            else:

                st.session_state.pop("historical_data", None)

                st.warning(
                    "Historical weather data is currently unavailable."
                )

        else:
            st.error("Unable to fetch weather data.")


# --------------------------------------------------
# DISPLAY WEATHER
# --------------------------------------------------

if "weather_data" in st.session_state:

    weather_data = st.session_state["weather_data"]

    current = weather_data["current"]

    temperature = current["temperature_2m"]

    weather_code = current["weather_code"]


    # --------------------------------------------------
    # WEATHER CONDITION AND ICON
    # --------------------------------------------------

    if weather_code == 0:

        condition = "Clear Sky"
        weather_icon = "☀️"

        card_color = (
            "linear-gradient(135deg, #f59e0b, #f97316)"
        )

    elif weather_code in [1, 2, 3]:

        condition = "Partly Cloudy"
        weather_icon = "⛅"

        card_color = (
            "linear-gradient(135deg, #64748b, #94a3b8)"
        )

    elif weather_code in [45, 48]:

        condition = "Foggy"
        weather_icon = "🌫️"

        card_color = (
            "linear-gradient(135deg, #64748b, #475569)"
        )

    elif weather_code in [51, 53, 55, 56, 57]:

        condition = "Drizzle"
        weather_icon = "🌦️"

        card_color = (
            "linear-gradient(135deg, #0ea5e9, #2563eb)"
        )

    elif weather_code in [61, 63, 65, 66, 67, 80, 81, 82]:

        condition = "Rainy"
        weather_icon = "🌧️"

        card_color = (
            "linear-gradient(135deg, #1e40af, #0f172a)"
        )

    elif weather_code in [71, 73, 75, 77, 85, 86]:

        condition = "Snowy"
        weather_icon = "❄️"

        card_color = (
            "linear-gradient(135deg, #38bdf8, #64748b)"
        )

    elif weather_code in [95, 96, 99]:

        condition = "Thunderstorm"
        weather_icon = "⛈️"

        card_color = (
            "linear-gradient(135deg, #334155, #111827)"
        )

    else:

        condition = "Unknown"
        weather_icon = "🌤️"

        card_color = (
            "linear-gradient(135deg, #475569, #64748b)"
        )


        # --------------------------------------------------
    # MAIN WEATHER CARD
    # --------------------------------------------------

    st.subheader(
        f"Weather Details - {st.session_state['selected_city']}"
    )

    st.markdown(
        f"""
        <div style="
            background: {card_color};
            padding: 30px;
            border-radius: 20px;
            text-align: center;
            color: white;
            margin: 15px 0;
            box-shadow: 0 8px 25px rgba(0,0,0,0.25);
        ">
            <div style="font-size: 65px;">{weather_icon}</div>
            <div style="font-size: 55px; font-weight: bold;">
                {temperature:.1f} °C
            </div>
            <div style="font-size: 25px; margin-top: 8px;">
                {condition}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


    # --------------------------------------------------
    # INTERACTIVE WEATHER MAP AND RAIN RADAR
    # --------------------------------------------------

    st.subheader("🗺️ Weather Map & Rain Radar")

    latitude = st.session_state["latitude"]
    longitude = st.session_state["longitude"]

    selected_city = st.session_state["selected_city"]
    rainfall = current["precipitation"]

    st.write(f"📍 Selected Location: {selected_city}")

    map_col1, map_col2 = st.columns(2)

    map_col1.metric("Latitude", f"{latitude:.4f}")
    map_col2.metric("Longitude", f"{longitude:.4f}")

    # Create map
    weather_map = folium.Map(
        location=[latitude, longitude],
        zoom_start=12,
        tiles="OpenStreetMap",
        zoom_control=True,
        scrollWheelZoom=True
    )

    # Rain or normal weather marker for selected city
    if rainfall > 0:
        marker_symbol = "🌧️"
        marker_text = "Rain detected at selected location"
    else:
        marker_symbol = "☀️"
        marker_text = "No current rainfall at selected location"

    folium.Marker(
        location=[latitude, longitude],
        popup=f"{selected_city}<br>{marker_text}",
        tooltip=f"{marker_symbol} {selected_city}",
        icon=folium.DivIcon(
            html=f"""
            <div style="
                font-size: 32px;
                width: 45px;
                text-align: center;
                text-shadow: 1px 1px 3px white;
            ">
                {marker_symbol}
            </div>
            """
        )
    ).add_to(weather_map)

    # Rain Radar Layer
    try:
        radar_response = requests.get(
            "https://api.rainviewer.com/public/weather-maps.json",
            timeout=15
        )

        radar_response.raise_for_status()
        radar_data = radar_response.json()

        radar_frames = radar_data.get("radar", {}).get("past", [])

        if radar_frames:
            latest_frame = radar_frames[-1]
            radar_path = latest_frame["path"]

            radar_url = (
                "https://tilecache.rainviewer.com"
                f"{radar_path}/256/{{z}}/{{x}}/{{y}}/2/1_1.png"
            )

            folium.TileLayer(
                tiles=radar_url,
                name="🌧️ Rainfall Radar",
                attr="RainViewer",
                overlay=True,
                control=True,
                show=True,
                opacity=0.75
            ).add_to(weather_map)

            st.success(
                "Rain radar layer added. Rainfall areas are highlighted where radar data is available."
            )

        else:
            st.info("Rain radar data is currently unavailable.")

    except (requests.RequestException, ValueError, KeyError):
        st.warning("Rain radar is temporarily unavailable.")

    # Map layer control
    folium.LayerControl(collapsed=False).add_to(weather_map)

    # Display map
    st_folium(
        weather_map,
        width=1100,
        height=500,
        key="weather_map"
    )

    st.caption(
        "🌧️ Radar colors indicate recent precipitation. "
        "The selected-city marker shows current precipitation from Open-Meteo."
    )

 


    # --------------------------------------------------
    # CURRENT WEATHER INFORMATION
    # --------------------------------------------------

    st.subheader("🌡️ Current Weather Information")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Temperature",
        f"{temperature} °C"
    )

    col2.metric(
        "Humidity",
        f"{current['relative_humidity_2m']} %"
    )

    col3.metric(
        "Wind Speed",
        f"{current['wind_speed_10m']} km/h"
    )

    col4, col5 = st.columns(2)

    col4.metric(
        "Feels Like",
        f"{current['apparent_temperature']} °C"
    )

    col5.metric(
        "Precipitation",
        f"{current['precipitation']} mm"
    )


    # --------------------------------------------------
    # WEATHER RECOMMENDATIONS
    # --------------------------------------------------

    st.subheader("💡 Weather Recommendations")

    if current["precipitation"] > 0:

        st.info(
            "🌧️ Rain detected. Carry an umbrella."
        )

    if temperature >= 35:

        st.warning(
            "☀️ High temperature! Stay hydrated and avoid direct sunlight."
        )

    elif temperature <= 20:

        st.info(
            "🧥 Cool weather. Carry a light jacket."
        )

    if current["wind_speed_10m"] >= 25:

        st.warning(
            "💨 High wind speed. Be careful outdoors."
        )

    if current["relative_humidity_2m"] >= 80:

        st.info(
            "💧 High humidity. Stay hydrated."
        )

    if (
        current["precipitation"] <= 0
        and temperature < 35
        and temperature > 20
        and current["wind_speed_10m"] < 25
        and current["relative_humidity_2m"] < 80
    ):

        st.success(
            "😊 Weather conditions look comfortable."
        )


    # --------------------------------------------------
    # NEXT 24 HOURS FORECAST
    # --------------------------------------------------

    st.subheader(
        "⏰ Next 24 Hours Temperature Forecast"
    )

    hourly_data = weather_data["hourly"]

    hourly_df = pd.DataFrame({

        "Time": pd.to_datetime(
            hourly_data["time"][:24]
        ).strftime("%b %d, %I:%M %p"),

        "Temperature": hourly_data["temperature_2m"][:24]

    })

    hourly_df = hourly_df.set_index("Time")

    st.line_chart(
        hourly_df,
        width="stretch"
    )


    # --------------------------------------------------
    # 7 DAY WEATHER FORECAST
    # --------------------------------------------------

    st.subheader("📅 7-Day Weather Forecast")

    daily_data = weather_data["daily"]

    daily_df = pd.DataFrame({

        "Date": daily_data["time"],

        "Maximum Temperature": daily_data[
            "temperature_2m_max"
        ],

        "Minimum Temperature": daily_data[
            "temperature_2m_min"
        ]

    })

    display_daily_df = daily_df.copy()

    display_daily_df["Date"] = pd.to_datetime(
        display_daily_df["Date"]
    ).dt.strftime("%b %d, %Y")

    st.dataframe(
        display_daily_df,
        width="stretch"
    )


    # --------------------------------------------------
    # DAILY CSV DOWNLOAD
    # --------------------------------------------------

    csv_data = daily_df.to_csv(index=False)

    st.download_button(
        label="📥 Download Weather Report",
        data=csv_data,
        file_name="weather_report.csv",
        mime="text/csv"
    )


    # --------------------------------------------------
    # 7 DAY TEMPERATURE CHART
    # --------------------------------------------------

    st.subheader("📊 7-Day Temperature Chart")

    chart_df = daily_df.copy()

    chart_df["Date"] = pd.to_datetime(
        chart_df["Date"]
    ).dt.strftime("%b %d")

    chart_df = chart_df.set_index("Date")

    st.line_chart(
        chart_df[
            ["Maximum Temperature", "Minimum Temperature"]
        ],
        width="stretch"
    )


    # --------------------------------------------------
    # WEATHER DATA ANALYSIS
    # --------------------------------------------------

    st.subheader("📈 Weather Data Analysis")

    df = analyze_weather(weather_data)

    st.dataframe(
        df,
        width="stretch"
    )


    # --------------------------------------------------
    # HISTORICAL WEATHER ANALYSIS
    # --------------------------------------------------

    st.subheader("📚 Historical Weather Analysis")

    if "historical_data" in st.session_state:

        historical_data = st.session_state["historical_data"]


        # HISTORICAL HOURLY DATA

        st.subheader(
            "⏰ Historical Hourly Weather Analysis"
        )

        historical_hourly = historical_data["hourly"]

        historical_hourly_df = pd.DataFrame({

            "Time": historical_hourly["time"],

            "Temperature": historical_hourly[
                "temperature_2m"
            ],

            "Humidity": historical_hourly[
                "relative_humidity_2m"
            ],

            "Precipitation": historical_hourly[
                "precipitation"
            ]

        })


        # Readable time labels

        historical_hourly_chart = (
            historical_hourly_df.copy()
        )

        historical_hourly_chart["Time"] = pd.to_datetime(
            historical_hourly_chart["Time"]
        ).dt.strftime("%b %d, %I %p")


        # HOURLY TEMPERATURE CHART

        st.write("🌡️ Hourly Temperature Trend")

        st.line_chart(
            historical_hourly_chart.set_index(
                "Time"
            )[["Temperature"]],
            width="stretch"
        )


        # HOURLY HUMIDITY CHART

        st.write("💧 Hourly Humidity Trend")

        st.line_chart(
            historical_hourly_chart.set_index(
                "Time"
            )[["Humidity"]],
            width="stretch"
        )


        # HOURLY RAINFALL CHART

        st.write("🌧️ Hourly Rainfall Trend")

        st.bar_chart(
            historical_hourly_chart.set_index(
                "Time"
            )[["Precipitation"]],
            width="stretch"
        )


        # HOURLY WEATHER INSIGHTS

        st.subheader("📊 Hourly Weather Insights")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Average Temperature",
            f"{historical_hourly_df['Temperature'].mean():.1f} °C"
        )

        col2.metric(
            "Average Humidity",
            f"{historical_hourly_df['Humidity'].mean():.1f} %"
        )

        col3.metric(
            "Highest Temperature",
            f"{historical_hourly_df['Temperature'].max():.1f} °C"
        )


        # HOURLY CSV DOWNLOAD

        hourly_csv = historical_hourly_df.to_csv(
            index=False
        )

        st.download_button(
            label="📥 Download Hourly Weather Data",
            data=hourly_csv,
            file_name="hourly_historical_weather.csv",
            mime="text/csv"
        )


        # --------------------------------------------------
        # HISTORICAL DAILY DATA
        # --------------------------------------------------

        historical_daily = historical_data["daily"]

        historical_df = pd.DataFrame({

            "Date": historical_daily["time"],

            "Maximum Temperature": historical_daily[
                "temperature_2m_max"
            ],

            "Minimum Temperature": historical_daily[
                "temperature_2m_min"
            ],

            "Precipitation": historical_daily[
                "precipitation_sum"
            ]

        })


        # Display historical records

        display_historical_df = historical_df.copy()

        display_historical_df["Date"] = pd.to_datetime(
            display_historical_df["Date"]
        ).dt.strftime("%b %d, %Y")

        st.write("Previous 7 Days Weather Records")

        st.dataframe(
            display_historical_df,
            width="stretch"
        )


        # --------------------------------------------------
        # HISTORICAL TEMPERATURE CHART
        # --------------------------------------------------

        st.subheader(
            "📊 Historical Temperature Trend"
        )

        historical_chart = historical_df.copy()

        historical_chart["Date"] = pd.to_datetime(
            historical_chart["Date"]
        ).dt.strftime("%b %d")

        historical_chart = historical_chart.set_index(
            "Date"
        )

        st.line_chart(
            historical_chart[
                ["Maximum Temperature", "Minimum Temperature"]
            ],
            width="stretch"
        )


        # --------------------------------------------------
        # HISTORICAL WEATHER SUMMARY
        # --------------------------------------------------

        st.subheader(
            "📈 Historical Weather Summary"
        )

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Average Daily Maximum Temperature",
            f"{historical_df['Maximum Temperature'].mean():.1f} °C"
        )

        col2.metric(
            "Highest Daily Maximum Temperature",
            f"{historical_df['Maximum Temperature'].max():.1f} °C"
        )

        col3.metric(
            "Total Rainfall",
            f"{historical_df['Precipitation'].sum():.1f} mm"
        )


        # HISTORICAL CSV DOWNLOAD

        historical_csv = historical_df.to_csv(
            index=False
        )

        st.download_button(
            label="📥 Download Historical Weather Report",
            data=historical_csv,
            file_name="historical_weather_report.csv",
            mime="text/csv"
        )

    else:

        st.info(
            "Historical weather data is not available right now."
        )

# --------------------------------------------------
# PROJECT INFORMATION
# --------------------------------------------------

st.divider()

st.subheader("ℹ️ About This Dashboard")

st.write("""
This Real-Time Weather Analytics Dashboard provides
current weather information, 24-hour forecasts,
7-day forecasts, historical weather analysis,
and an interactive weather map.
""")

st.caption("Weather Data Source: Open-Meteo API")
st.caption("Rain Radar Source: RainViewer")
st.caption("Developed using Python, Streamlit, Pandas and Folium.")