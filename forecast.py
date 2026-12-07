
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from weather_api import get_weather_by_coordinates

st.markdown("""
<div class="section-heading">📅 Weather Forecast</div>
<p style="color:#bfdbfe;">
Explore upcoming weather conditions with interactive weather charts.
</p>
""", unsafe_allow_html=True)

# ---------------- LOCATION ----------------

place = st.session_state.get("selected_place")

if not place:
    st.info("Please select a city first from the Home or Search page.")
    st.stop()

latitude = place.get("latitude")
longitude = place.get("longitude")

if latitude is None or longitude is None:
    st.error("Location coordinates are unavailable.")
    st.stop()

city = place.get("city") or place.get("name", "Location")
district = place.get("district", "")
state = place.get("region", "Tamil Nadu")

st.markdown(f"### 📍 {city}, {district}, {state}")

# ---------------- WEATHER CONDITIONS ----------------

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
    56: ("🌧️", "Freezing Drizzle"),
    57: ("🌧️", "Dense Freezing Drizzle"),
    61: ("🌦️", "Slight Rain"),
    63: ("🌧️", "Moderate Rain"),
    65: ("🌧️", "Heavy Rain"),
    66: ("🌧️", "Freezing Rain"),
    67: ("🌧️", "Heavy Freezing Rain"),
    71: ("🌨️", "Slight Snow"),
    73: ("🌨️", "Moderate Snow"),
    75: ("❄️", "Heavy Snow"),
    77: ("🌨️", "Snow Grains"),
    80: ("🌦️", "Slight Rain Showers"),
    81: ("🌧️", "Moderate Rain Showers"),
    82: ("⛈️", "Violent Rain Showers"),
    85: ("🌨️", "Snow Showers"),
    86: ("❄️", "Heavy Snow Showers"),
    95: ("⛈️", "Thunderstorm"),
    96: ("⛈️", "Thunderstorm with Hail"),
    99: ("⛈️", "Heavy Thunderstorm")
}


def get_condition(code, is_day=1):
    if code is None:
        return "❔", "Unavailable"

    try:
        code = int(code)
    except (ValueError, TypeError):
        return "❔", "Unavailable"

    if code == 0 and is_day == 0:
        return "🌙", "Clear Night"

    return conditions.get(code, ("🌡️", "Other Conditions"))


def safe_values(values, length):
    values = values or []
    return list(values[:length]) + [None] * max(0, length - len(values))


# ---------------- REFRESH ----------------

if st.button("🔄 Refresh Forecast"):
    st.session_state.pop("forecast_data", None)
    st.session_state.pop("forecast_location", None)
    st.rerun()

# ---------------- LOAD DATA ----------------

current_location = (latitude, longitude)

if (
    "forecast_data" not in st.session_state
    or st.session_state.get("forecast_location") != current_location
):
    with st.spinner("Loading live weather forecast..."):
        try:
            data = get_weather_by_coordinates(latitude, longitude)

            if not isinstance(data, dict):
                st.error("Weather API did not return valid data.")
                st.stop()

            st.session_state["forecast_data"] = data
            st.session_state["forecast_location"] = current_location

        except Exception as error:
            st.error(f"Unable to load forecast: {error}")
            st.stop()

data = st.session_state["forecast_data"]
hourly = data.get("hourly") or {}
daily = data.get("daily") or {}

# ---------------- HOURLY FORECAST ----------------

st.markdown("### 🕒 Next 24 Hours")

times = (hourly.get("time") or [])[:24]

if times:
    count = len(times)

    hourly_df = pd.DataFrame({
        "Time": times,
        "Temperature": safe_values(hourly.get("temperature_2m"), count),
        "Humidity": safe_values(hourly.get("relative_humidity_2m"), count),
        "Rain Probability": safe_values(
            hourly.get("precipitation_probability"), count
        ),
        "Rainfall": safe_values(hourly.get("precipitation"), count),
        "Weather Code": safe_values(hourly.get("weather_code"), count),
        "Day": safe_values(hourly.get("is_day"), count)
    })

    hourly_df["Time"] = pd.to_datetime(hourly_df["Time"])
    hourly_df["Symbol"] = [
        get_condition(code, day)[0]
        for code, day in zip(
            hourly_df["Weather Code"], hourly_df["Day"]
        )
    ]
    hourly_df["Condition"] = [
        get_condition(code, day)[1]
        for code, day in zip(
            hourly_df["Weather Code"], hourly_df["Day"]
        )
    ]

    st.markdown("#### 🌡️ Hourly Temperature Trend")

    chart_data = hourly_df.dropna(subset=["Temperature"]).copy()

    if not chart_data.empty:
        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=chart_data["Time"],
            y=chart_data["Temperature"],
            mode="lines+markers+text",
            name="Temperature",
            text=chart_data["Symbol"],
            textposition="top center",
            textfont=dict(size=19),
            marker=dict(size=9),
            line=dict(width=3),
            customdata=chart_data[
                ["Condition", "Rain Probability", "Rainfall", "Humidity"]
            ].fillna("Unavailable").values,
            hovertemplate=(
                "<b>%{x|%d %b, %I:%M %p}</b><br>"
                "Temperature: %{y:.1f} °C<br>"
                "Condition: %{customdata[0]}<br>"
                "Rain probability: %{customdata[1]} %<br>"
                "Rainfall: %{customdata[2]} mm<br>"
                "Humidity: %{customdata[3]} %"
                "<extra></extra>"
            )
        ))

        fig.update_layout(
            height=440,
            template="plotly_dark",
            title="Temperature with Weather Conditions",
            xaxis_title="Time",
            yaxis_title="Temperature (°C)",
            hovermode="x unified",
            margin=dict(l=20, r=20, t=65, b=20)
        )

        st.plotly_chart(fig, use_container_width=True)

    else:
        st.info("Hourly temperature data is unavailable.")

    st.markdown("#### 📋 Hourly Weather Details")

    display_hourly = hourly_df[
        ["Time", "Symbol", "Condition", "Temperature",
         "Humidity", "Rain Probability", "Rainfall"]
    ].copy()

    display_hourly["Time"] = display_hourly["Time"].dt.strftime(
        "%d %b, %I:%M %p"
    )

    display_hourly = display_hourly.rename(columns={
        "Symbol": "Weather",
        "Condition": "Condition",
        "Temperature": "Temperature (°C)",
        "Humidity": "Humidity (%)",
        "Rain Probability": "Rain Probability (%)",
        "Rainfall": "Rainfall (mm)"
    })

    st.dataframe(
        display_hourly,
        use_container_width=True,
        hide_index=True
    )

else:
    st.warning("Hourly forecast is unavailable.")

# ---------------- 7-DAY FORECAST ----------------

st.markdown("### 📆 Next 7 Days")

dates = daily.get("time") or []

if dates:
    count = len(dates)

    daily_df = pd.DataFrame({
        "Date": dates,
        "Max Temperature": safe_values(
            daily.get("temperature_2m_max"), count
        ),
        "Min Temperature": safe_values(
            daily.get("temperature_2m_min"), count
        ),
        "Rainfall": safe_values(daily.get("rain_sum"), count),
        "Rain Probability": safe_values(
            daily.get("precipitation_probability_max"), count
        ),
        "Weather Code": safe_values(daily.get("weather_code"), count)
    })

    daily_df["Symbol"] = [
        get_condition(code)[0] for code in daily_df["Weather Code"]
    ]

    daily_df["Condition"] = [
        get_condition(code)[1] for code in daily_df["Weather Code"]
    ]

    st.markdown("#### 🌡️ Daily Temperature Comparison")

    chart_daily = daily_df.dropna(
        subset=["Max Temperature", "Min Temperature"],
        how="all"
    ).copy()

    if not chart_daily.empty:
        fig_daily = go.Figure()

        fig_daily.add_trace(go.Scatter(
            x=chart_daily["Date"],
            y=chart_daily["Max Temperature"],
            mode="lines+markers+text",
            name="Maximum Temperature",
            text=chart_daily["Symbol"],
            textposition="top center",
            textfont=dict(size=20),
            marker=dict(size=9),
            line=dict(width=3),
            customdata=chart_daily[
                ["Condition", "Rain Probability", "Rainfall"]
            ].fillna("Unavailable").values,
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Maximum: %{y:.1f} °C<br>"
                "Condition: %{customdata[0]}<br>"
                "Rain probability: %{customdata[1]} %<br>"
                "Rainfall: %{customdata[2]} mm"
                "<extra></extra>"
            )
        ))

        fig_daily.add_trace(go.Scatter(
            x=chart_daily["Date"],
            y=chart_daily["Min Temperature"],
            mode="lines+markers",
            name="Minimum Temperature",
            marker=dict(size=8),
            line=dict(width=3, dash="dot"),
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Minimum: %{y:.1f} °C"
                "<extra></extra>"
            )
        ))

        fig_daily.update_layout(
            height=440,
            template="plotly_dark",
            title="7-Day Temperature and Weather Conditions",
            xaxis_title="Date",
            yaxis_title="Temperature (°C)",
            hovermode="x unified",
            margin=dict(l=20, r=20, t=65, b=20)
        )

        st.plotly_chart(fig_daily, use_container_width=True)

    else:
        st.info("Daily temperature data is unavailable.")

    st.markdown("#### 📋 7-Day Weather Details")

    display_daily = daily_df[
        ["Date", "Symbol", "Condition", "Max Temperature",
         "Min Temperature", "Rainfall", "Rain Probability"]
    ].copy()

    display_daily = display_daily.rename(columns={
        "Symbol": "Weather",
        "Max Temperature": "Max Temperature (°C)",
        "Min Temperature": "Min Temperature (°C)",
        "Rainfall": "Rainfall (mm)",
        "Rain Probability": "Rain Probability (%)"
    })

    st.dataframe(
        display_daily,
        use_container_width=True,
        hide_index=True
    )

    csv = display_daily.to_csv(index=False).encode("utf-8")

    st.download_button(
        "⬇️ Download 7-Day Forecast CSV",
        data=csv,
        file_name="weather_7_day_forecast.csv",
        mime="text/csv"
    )

else:
    st.warning("Daily forecast is unavailable.")

st.caption(
    "Weather forecast data provided by Open-Meteo. "
    "Weather symbols represent forecast conditions, not guaranteed outcomes."
)
