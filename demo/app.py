"""Demo: pick a city and a day, and see the AQI forecasts made on that day."""

from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

DATA = Path(__file__).parent / "data" / "demo_forecasts.csv"
HORIZONS = [1, 3, 7]
MODELS = {1: "Gradient boosting", 3: "GRU", 7: "GRU"}
BLUE, GRAY, ORANGE = "#257de0", "#8f8e87", "#f47230"


def category(aqi):
    """India's official AQI categories (CPCB)."""
    for limit, name in [(50, "Good"), (100, "Satisfactory"), (200, "Moderate"),
                        (300, "Poor"), (400, "Very poor")]:
        if aqi <= limit:
            return name
    return "Severe"


@st.cache_data
def load():
    return pd.read_csv(DATA, parse_dates=["Date"])


st.set_page_config(page_title="India AQI forecast", layout="centered")
st.title("India AQI forecast")
st.write("AQI forecasts 1, 3 and 7 days ahead for 53 Indian cities.")

data = load()
cities = sorted(data["City"].unique())

left, right = st.columns(2)
city = left.selectbox("City", cities, index=cities.index("Delhi"))
rows = data[data["City"] == city].set_index("Date").sort_index()
chosen = right.date_input(
    "Forecast made at the end of",
    value=rows.index.max(),
    min_value=pd.Timestamp("2025-02-01"),
    max_value=rows.index.max(),
    format="DD/MM/YYYY",
)
day = pd.Timestamp(chosen)

if day not in rows.index:
    st.warning(f"{city} has no AQI reading for this day. Please pick another date.")
    st.stop()

if city == "Satna" and day >= pd.Timestamp("2026-01-01"):
    st.warning("Satna's sensor appears stuck at 70–71 in 2026, so these numbers aren't reliable.")

today = rows.loc[day]
st.subheader(f"{city}: AQI {today['AQI']:.0f} on {day:%d %b %Y} ({category(today['AQI'])})")

points = []
for column, h in zip(st.columns(3), HORIZONS):
    target_day = day + pd.Timedelta(days=h)
    forecast, actual = today[f"forecast_{h}"], today[f"actual_{h}"]
    points.append({"Date": target_day, "AQI": forecast, "Series": "Forecast"})

    with column.container(border=True):
        st.metric(f"{target_day:%a %d %b}", f"{forecast:.0f}", f"{forecast - today['AQI']:+.0f} vs today",
                  delta_color="inverse")
        st.write(f"**{category(forecast)}**")
        st.write(f"Chance above 300: {today[f'chance_{h}']:.0%}")
        if today[f"alert_{h}"]:
            st.error("Very poor air alert")
        if pd.notna(actual):
            st.caption(f"Actual: {actual:.0f}")
            points.append({"Date": target_day, "AQI": actual, "Series": "Actual, later"})
        st.caption(MODELS[h])

history = rows.loc[day - pd.Timedelta(days=30):day, ["AQI"]].reset_index()
history["Series"] = "Past AQI"
chart_data = pd.concat([history, pd.DataFrame(points)], ignore_index=True)

base = alt.Chart(chart_data).encode(
    x=alt.X("Date:T", title=None, axis=alt.Axis(format="%d %b", grid=False)),
    y=alt.Y("AQI:Q", title="AQI", scale=alt.Scale(zero=True)),
    color=alt.Color("Series:N", title=None, legend=alt.Legend(orient="top"),
                    scale=alt.Scale(domain=["Past AQI", "Forecast", "Actual, later"],
                                    range=[GRAY, BLUE, ORANGE])),
    tooltip=[alt.Tooltip("Date:T", format="%d %b %Y"), "Series:N", alt.Tooltip("AQI:Q", format=".0f")],
)
line = base.transform_filter(alt.datum.Series == "Past AQI").mark_line(strokeWidth=2)
dots = base.transform_filter(alt.datum.Series != "Past AQI").mark_point(size=90, filled=True, opacity=1)
st.altair_chart(line + dots, width="stretch")

errors = [
    f"{h} day{'s' if h > 1 else ''}: {(rows[f'forecast_{h}'] - rows[f'actual_{h}']).abs().mean():.0f} points"
    for h in HORIZONS
]
st.write(f"**Average error for {city} in 2025–26:** " + " · ".join(errors))
st.caption(
    "These are saved forecasts from models trained on 2019–2023 data, not a live feed. "
    "Contains information from [India CPCB Air Quality](https://github.com/Vonter/india-cpcb-aqi), "
    "made available here under the [Open Database License](http://opendatacommons.org/licenses/odbl/1.0/). "
    "Readings originally published by the Central Pollution Control Board (CPCB)."
)
