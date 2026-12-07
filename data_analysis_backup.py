
import pandas as pd
import matplotlib.pyplot as plt

def analyze_weather(weather_data):

    current = weather_data["current"]

    df = pd.DataFrame([{
        "Temperature": current["temperature_2m"],
        "Humidity": current["relative_humidity_2m"],
        "Feels Like": current["apparent_temperature"],
        "Precipitation": current["precipitation"],
        "Wind Speed": current["wind_speed_10m"]
    }])

    print("\n WEATHER DATA")
    print(df)

    print("\n STATISTICAL ANALYSIS")

    print("Average Temperature:", df["Temperature"].mean())
    print("Maximum Temperature:", df["Temperature"].max())
    print("Minimum Temperature:", df["Temperature"].min())
    print("Average Humidity:", df["Humidity"].mean())

    # Temperature Visualization
    plt.figure(figsize=(8, 5))

    plt.bar(
        ["Temperature"],
        [df["Temperature"].mean()]
    )

    plt.title("Current Temperature Analysis")
    plt.ylabel("Temperature (°C)")

    plt.savefig("temperature_chart.png")
    plt.close()

    return df

