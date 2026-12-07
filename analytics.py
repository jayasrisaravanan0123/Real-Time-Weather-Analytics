
import streamlit as st
import pandas as pd
from weather_api import get_historical_weather

st.markdown("""
<div class="section-heading">📊 Weather Analytics</div>
<p style="color:#bfdbfe;">
Understand historical temperature, rainfall and humidity patterns.
</p>
""", unsafe_allow_html=True)

place = st.session_state.get("selected_place")

if not place:
    st.info("Please select a city first from the Search page.")
    st.stop()

city = place.get("city", place.get("name", "Location"))
district = place.get("district", "")
state = place.get("region", "Tamil Nadu")

st.markdown(f"### 📍 {city}, {district}, {state}")

try:
    with st.spinner("Analyzing previous 7 days of weather..."):
        data = get_historical_weather(
            place["latitude"],
            place["longitude"]
        )

except Exception as e:
    st.error(f"Unable to load historical data: {e}")
    st.stop()

if not data:
    st.error("Historical weather data is unavailable.")
    st.stop()

daily = data.get("daily", {})
hourly = data.get("hourly", {})

dates = daily.get("time", [])

if not dates:
    st.warning("No historical records available.")
    st.stop()


# Safely align daily values with dates
def safe_values(values, length):
    values = values or []
    return list(values[:length]) + [None] * max(0, length - len(values))


df = pd.DataFrame({
    "Date": dates,
    "Max Temperature (°C)": safe_values(
        daily.get("temperature_2m_max"), len(dates)
    ),
    "Min Temperature (°C)": safe_values(
        daily.get("temperature_2m_min"), len(dates)
    ),
    "Rainfall (mm)": safe_values(
        daily.get("precipitation_sum"), len(dates)
    )
})


# Calculate daily average humidity from hourly data
hourly_times = hourly.get("time", [])
hourly_humidity = hourly.get("relative_humidity_2m", [])

if hourly_times and hourly_humidity:
    humidity_df = pd.DataFrame({
        "Date": [str(t)[:10] for t in hourly_times],
        "Humidity (%)": hourly_humidity
    })

    humidity_df = humidity_df.dropna(
        subset=["Humidity (%)"]
    )

    daily_humidity = (
        humidity_df.groupby("Date")["Humidity (%)"]
        .mean()
        .round(1)
    )

    df["Humidity (%)"] = df["Date"].map(daily_humidity)
else:
    df["Humidity (%)"] = None


# Convert numerical columns
numeric_columns = [
    "Max Temperature (°C)",
    "Min Temperature (°C)",
    "Rainfall (mm)",
    "Humidity (%)"
]

for column in numeric_columns:
    df[column] = pd.to_numeric(df[column], errors="coerce")


st.markdown("### 📌 Historical Weather Summary")

col1, col2, col3 = st.columns(3)

if df["Max Temperature (°C)"].notna().any():
    col1.metric(
        "Highest Temperature",
        f"{df['Max Temperature (°C)'].max():.1f} °C"
    )

if df["Min Temperature (°C)"].notna().any():
    col2.metric(
        "Lowest Temperature",
        f"{df['Min Temperature (°C)'].min():.1f} °C"
    )

if df["Rainfall (mm)"].notna().any():
    col3.metric(
        "Total Rainfall",
        f"{df['Rainfall (mm)'].sum():.1f} mm"
    )

st.divider()

if df["Max Temperature (°C)"].notna().any():
    st.markdown("### 🌡️ Temperature Analysis")

    temperature_df = df.set_index("Date")[
        ["Max Temperature (°C)", "Min Temperature (°C)"]
    ]

    st.line_chart(temperature_df)

    st.caption(
        "This chart compares the highest and lowest temperatures "
        "recorded each day."
    )

if df["Rainfall (mm)"].notna().any():
    st.markdown("### 🌧️ Rainfall Analysis")

    rainfall_df = df.set_index("Date")["Rainfall (mm)"]

    st.bar_chart(rainfall_df)

    st.caption(
        "Rainfall is measured in millimetres (mm) per day."
    )

if df["Humidity (%)"].notna().any():
    st.markdown("### 💧 Humidity Analysis")

    humidity_chart = df.set_index("Date")["Humidity (%)"]

    st.line_chart(humidity_chart)

    st.caption(
        "Humidity represents the daily average relative humidity (%)."
    )
else:
    st.info("Historical humidity data is unavailable for this period.")

st.markdown("### 📋 Historical Weather Records")

st.dataframe(
    df,
    use_container_width=True,
    hide_index=True
)

csv = df.to_csv(index=False).encode("utf-8")

st.download_button(
    "⬇️ Download Historical Data CSV",
    data=csv,
    file_name="previous_7_days_weather.csv",
    mime="text/csv"
)

st.caption("Historical weather data provided by Open-Meteo.")

