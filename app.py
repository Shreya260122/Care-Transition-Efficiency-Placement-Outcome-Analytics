import pandas as pd
import streamlit as st
import plotly.express as px

st.set_page_config(page_title="Care Transition Efficiency", layout="wide")


@st.cache_data
def load_data():
    return pd.read_csv("data/metrics_data.csv", parse_dates=["date"])


df = load_data()

st.title("Care Transition Efficiency & Placement Outcome Analytics")
st.caption(
    "UAC care pipeline: CBP custody → HHS care → sponsor placement. "
    "The data covers Sunday to Thursday reporting days only."
)

# ---- Sidebar: date filter ----
st.sidebar.header("Filters")
min_d, max_d = df["date"].min().date(), df["date"].max().date()
rng = st.sidebar.date_input(
    "Date range", value=(min_d, max_d), min_value=min_d, max_value=max_d
)

if len(rng) != 2:
    st.info("Select both a start date and an end date.")
    st.stop()

start, end = rng
f = df[(df["date"] >= pd.Timestamp(start)) & (df["date"] <= pd.Timestamp(end))]

if f.empty:
    st.warning("No data in this date range.")
    st.stop()

# ---- Summary numbers ----
c1, c2, c3, c4 = st.columns(4)
c1.metric("Reporting days", f"{len(f):,}")
c2.metric("Avg discharged per day", f"{f['discharged'].mean():,.0f}")
c3.metric("Avg apprehended per day", f"{f['apprehended'].mean():,.0f}")
c4.metric("Children in HHS care (last day)", f"{f['in_hhs'].iloc[-1]:,.0f}")

# ---- Chart ----
fig = px.line(
    f,
    x="date",
    y="in_hhs",
    title="Children in HHS care over time",
    labels={"date": "Date", "in_hhs": "Children in HHS care"},
)
st.plotly_chart(fig)  
# ---- Inflow vs outflow (7 reporting-day averages) ----
f = f.copy()
f["apprehended_7"] = f["apprehended"].rolling(7).mean()
f["discharged_7"] = f["discharged"].rolling(7).mean()

fig2 = px.line(
    f,
    x="date",
    y=["apprehended_7", "discharged_7"],
    title="Arrivals vs discharges (7 reporting-day average)",
    labels={"date": "Date", "value": "Children per reporting day", "variable": ""},
)
st.plotly_chart(fig2)

st.caption(
    "Discharges often exceed apprehensions while HHS care stays flat, so these "
    "two lines alone do not explain changes in HHS care (see the reconciliation "
    "notes in the report)."
)