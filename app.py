import os

import pandas as pd
import streamlit as st
import plotly.express as px

st.set_page_config(page_title="Care Transition Efficiency", layout="wide")


@st.cache_data
def load_data():
    d = pd.read_csv("data/metrics_data.csv", parse_dates=["date"])
    d = d.sort_values("date").reset_index(drop=True)
    # rolling columns are calculated on the full file, then filtered later
    d["apprehended_7"] = d["apprehended"].rolling(7).mean()
    d["discharged_7"] = d["discharged"].rolling(7).mean()
    d["transfer_eff_7"] = d["transfer_efficiency"].rolling(7).mean()
    d["discharge_eff_7"] = d["discharge_effectiveness"].rolling(7).mean()
    return d


@st.cache_data
def load_periods():
    path = "report/backlog_periods.csv"
    if not os.path.exists(path):
        return pd.DataFrame(columns=["start", "end"])
    return pd.read_csv(path, parse_dates=["start", "end"])


df = load_data()
periods = load_periods()

st.title("Care Transition Efficiency & Placement Outcome Analytics")
st.caption(
    "UAC care pipeline: CBP custody → HHS care → sponsor placement. "
    "The data covers Sunday to Thursday reporting days only."
)

# ---------------- Sidebar ----------------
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

st.sidebar.header("Display options")
show_periods = st.sidebar.checkbox("Shade HHS build-up periods", value=True)
eff_choice = st.sidebar.radio(
    "Efficiency metric",
    ["Transfer efficiency", "Discharge effectiveness"],
)
smooth = st.sidebar.checkbox("Use 7-reporting-day average", value=True)

# ---------------- Summary cards ----------------
c1, c2, c3, c4 = st.columns(4)
c1.metric("Reporting days", f"{len(f):,}")
c2.metric("Avg discharged per day", f"{f['discharged'].mean():,.0f}")
c3.metric("Avg apprehended per day", f"{f['apprehended'].mean():,.0f}")
c4.metric("Children in HHS care (last day)", f"{f['in_hhs'].iloc[-1]:,.0f}")

# ---------------- Pipeline snapshot ----------------
st.subheader("Care pipeline snapshot (averages per reporting day)")
p1, p2, p3, p4, p5 = st.columns(5)
p1.metric("Apprehended", f"{f['apprehended'].mean():,.0f}")
p2.metric("In CBP custody", f"{f['in_cbp'].mean():,.0f}")
p3.metric("Transferred to HHS", f"{f['transferred'].mean():,.0f}")
p4.metric("In HHS care", f"{f['in_hhs'].mean():,.0f}")
p5.metric("Discharged to sponsors", f"{f['discharged'].mean():,.0f}")
st.caption(
    "Apprehended → CBP custody → transferred → HHS care → discharged. "
    "These flows do not fully reconcile with changes in the custody counts, "
    "so read them as indicators, not an exact count of children moving "
    "between stages."
)

# ---------------- Bottleneck view: HHS care ----------------
st.subheader("Bottleneck view: children in HHS care")
fig = px.line(
    f,
    x="date",
    y="in_hhs",
    labels={"date": "Date", "in_hhs": "Children in HHS care"},
)
if show_periods and not periods.empty:
    for _, r in periods.iterrows():
        x0 = max(r["start"], f["date"].min())
        x1 = min(r["end"], f["date"].max())
        if x0 < x1:
            fig.add_vrect(x0=x0, x1=x1, fillcolor="orange",
                          opacity=0.25, line_width=0)
st.plotly_chart(fig)
st.caption(
    "Shaded bands: runs of 15+ reporting days where care was higher than 7 "
    "reporting days earlier. The chart shows when care grew, not why."
)

# ---------------- Arrivals vs discharges ----------------
st.subheader("Arrivals vs discharges")
if smooth:
    cols = ["apprehended_7", "discharged_7"]
    ttl = "Arrivals vs discharges (7 reporting-day average)"
else:
    cols = ["apprehended", "discharged"]
    ttl = "Arrivals vs discharges (daily)"
fig2 = px.line(
    f,
    x="date",
    y=cols,
    title=ttl,
    labels={"date": "Date", "value": "Children per reporting day", "variable": ""},
)
st.plotly_chart(fig2)
st.caption(
    "Discharges often exceed apprehensions while HHS care stays flat, so these "
    "two lines alone do not explain changes in HHS care."
)

# ---------------- Efficiency panel ----------------
st.subheader("Efficiency panel")
if eff_choice == "Transfer efficiency":
    ycol = "transfer_eff_7" if smooth else "transfer_efficiency"
    note = (
        "Transferred ÷ children in CBP custody. Values can exceed 1 because "
        "custody is a point-in-time count while transfers cover the whole day."
    )
else:
    ycol = "discharge_eff_7" if smooth else "discharge_effectiveness"
    note = (
        "Discharged ÷ children in HHS care. Low values from March 2025 reflect "
        "very small flows relative to the number in care, not necessarily "
        "worse placement outcomes."
    )

fig3 = px.line(
    f,
    x="date",
    y=ycol,
    title=eff_choice + (" (7 reporting-day average)" if smooth else " (daily)"),
    labels={"date": "Date", ycol: eff_choice},
)
st.plotly_chart(fig3)
st.caption(note) 