import streamlit as st
import pandas as pd
import plotly.express as px

# -----------------------------
# 1. PAGE CONFIGURATION
# -----------------------------
st.set_page_config(
    page_title="Carolinas Flight Dashboard",
    page_icon="✈️",
    layout="wide"
)

# -----------------------------
# 2. LOAD CLEANED DATA
# -----------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("data/flights_clean.csv")
    df["FlightDate"] = pd.to_datetime(df["FlightDate"])

    return df

df = load_data()

# -----------------------------
# 3. PAGE HEADER
# -----------------------------
st.title("✈️ Carolinas Flight Reliability Dashboard")

st.write(
    "Explore airline reliability, airport performance, "
    "and flight delays across the Carolinas."
)

st.caption("Created by: Ryan, Laci, Sri, and David | INFO 450")

st.divider()

# -----------------------------
# 4. INTERACTIVE FILTERS
# -----------------------------
st.subheader("Filter Flights")

col1, col2 = st.columns(2)

with col1:
    airports = ["All Airports"] + sorted(df["Origin"].dropna().unique().tolist())

    selected_airport = st.selectbox(
        "Select Airport",
        airports
    )

with col2:
    airlines = sorted(
        df["Reporting_Airline"].dropna().unique().tolist()
    )

    selected_airlines = st.multiselect(
        "Select Airlines",
        airlines,
        default=airlines
    )

# Apply filters
filtered = df.copy()

if selected_airport != "All Airports":
    filtered = filtered[
        filtered["Origin"] == selected_airport
    ]

filtered = filtered[
    filtered["Reporting_Airline"].isin(selected_airlines)
]

# Separate completed flights
completed = filtered[
    (filtered["Cancelled"] == 0) &
    (filtered["Diverted"] == 0)
].copy()

st.divider()

# -----------------------------
# 5. KEY PERFORMANCE INDICATORS
# -----------------------------
st.subheader("Flight Performance")

total_flights = len(filtered)

if total_flights > 0:
    on_time_rate = (
        completed["ArrDel15"].eq(0).mean() * 100
        if len(completed) > 0 else 0
    )

    cancellation_rate = (
        filtered["Cancelled"].eq(1).mean() * 100
    )

    average_delay = (
        completed["ArrDelay"].mean()
        if len(completed) > 0 else 0
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("On-Time Arrival", f"{on_time_rate:.1f}%")
    col2.metric("Cancellation Rate", f"{cancellation_rate:.2f}%")
    col3.metric("Average Arrival Delay", f"{average_delay:.1f} min")

else:
    st.warning("No flights match the selected filters.")

st.divider()

# -----------------------------
# 6. CHART 1: ON-TIME RATE BY AIRPORT
# -----------------------------
st.subheader("On-Time Performance by Airport")

airport_data = completed.groupby("Origin").agg(
    Total_Flights=("ArrDel15", "count"),
    On_Time=("ArrDel15", lambda x: (x == 0).sum())
).reset_index()

airport_data["On_Time_Rate"] = (
    airport_data["On_Time"] /
    airport_data["Total_Flights"] * 100
)

fig1 = px.bar(
    airport_data,
    x="Origin",
    y="On_Time_Rate",
    text_auto=".1f",
    title="On-Time Arrival Percentage by Airport",
    labels={
        "Origin": "Airport",
        "On_Time_Rate": "On-Time Arrival (%)"
    }
)

fig1.update_layout(yaxis_range=[0, 100])

st.plotly_chart(fig1, width="stretch")

# -----------------------------
# 7. CHART 2: DELAY BY DAY OF WEEK
# -----------------------------
st.subheader("Average Arrival Delay by Day")

day_data = completed.groupby("DayOfWeek")["ArrDelay"].mean().reset_index()

day_names = {
    1: "Monday",
    2: "Tuesday",
    3: "Wednesday",
    4: "Thursday",
    5: "Friday",
    6: "Saturday",
    7: "Sunday"
}

day_data["Day"] = day_data["DayOfWeek"].map(day_names)

fig2 = px.bar(
    day_data,
    x="Day",
    y="ArrDelay",
    text_auto=".1f",
    title="Average Arrival Delay by Day of Week",
    labels={
        "Day": "Day",
        "ArrDelay": "Average Delay (Minutes)"
    }
)

st.plotly_chart(fig2, width="stretch")

st.divider()

# -----------------------------
# 8. SUMMARY TABLE
# -----------------------------
st.subheader("Airline Performance Summary")

airline_summary = completed.groupby(
    "Reporting_Airline"
).agg(
    Total_Flights=("ArrDelay", "count"),
    Average_Delay=("ArrDelay", "mean"),
    On_Time_Rate=("ArrDel15", lambda x: (x == 0).mean() * 100)
).reset_index()

airline_summary = airline_summary.rename(
    columns={
        "Reporting_Airline": "Airline",
        "Total_Flights": "Completed Flights",
        "Average_Delay": "Average Delay (Minutes)",
        "On_Time_Rate": "On-Time Rate (%)"
    }
)

st.dataframe(
    airline_summary.round(2),
    hide_index=True,
    width="stretch"
)

st.caption(
    "Source: U.S. Bureau of Transportation Statistics. "
    "Delay metrics include completed flights only. "
    "Cancellation rates use all scheduled flights."
)
