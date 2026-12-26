import os

import numpy as np
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="Care Transition Efficiency", layout="wide")

# ---------------- Colours and styling ----------------
PALETTE = ["#2BB3D6", "#FFA94D", "#4CD697", "#FF6B5E", "#B79CED"]

st.markdown(
    """
    <style>
    h1 {color: #3CC8EB;}
    h2, h3 {color: #7FD8F0;}
    div[data-testid="stMetric"] {
        background: #161C24;
        border-left: 6px solid #2BB3D6;
        padding: 12px 16px;
        border-radius: 8px;
    }
    button[data-baseweb="tab"] {font-weight: 600;}
    </style>
    """,
    unsafe_allow_html=True,
)

# Draw every chart with our own colours, not Streamlit's default chart theme
_plotly_chart = st.plotly_chart


def _chart(fig, *args, **kwargs):
    kwargs.setdefault("theme", None)
    return _plotly_chart(fig, *args, **kwargs)


st.plotly_chart = _chart


# ---------------- Helpers ----------------
def note(what, read):
    st.caption(f"**What it shows:** {what}  \n**How to read it:** {read}")


def style(fig, height=380):
    fig.update_layout(
        template="plotly_dark",
        height=height,
        margin=dict(l=10, r=10, t=50, b=10),
        hovermode="x unified",
        legend=dict(orientation="h", y=-0.2, title=None),
        colorway=PALETTE,
        paper_bgcolor="#0B0F14",
        plot_bgcolor="#0B0F14",
    )
    fig.update_xaxes(gridcolor="#26303B")
    fig.update_yaxes(gridcolor="#26303B")
    return fig


@st.cache_data
def load_data():
    d = pd.read_csv("data/metrics_data.csv", parse_dates=["date"])
    d = d.sort_values("date").reset_index(drop=True)
    # rolling columns are calculated on the full file, then filtered later
    d["apprehended_7"] = d["apprehended"].rolling(7).mean()
    d["discharged_7"] = d["discharged"].rolling(7).mean()
    d["transfer_eff_7"] = d["transfer_efficiency"].rolling(7).mean()
    d["discharge_eff_7"] = d["discharge_effectiveness"].rolling(7).mean()
    # throughput over 7 and 30 reporting days
    d["throughput_7"] = (
        d["discharged"].rolling(7).sum() / d["apprehended"].rolling(7).sum()
    )
    d["throughput_30"] = (
        d["discharged"].rolling(30).sum() / d["apprehended"].rolling(30).sum()
    )
    # early-warning tiers: change in HHS care over 7, 15 and 30 reporting days
    d["hhs_chg_7"] = d["in_hhs"].pct_change(7) * 100
    d["hhs_chg_15"] = d["in_hhs"].pct_change(15) * 100
    d["hhs_chg_30"] = d["in_hhs"].pct_change(30) * 100
    d["dis_7_chg"] = d["discharged_7"].pct_change(7) * 100
    return d.replace([np.inf, -np.inf], np.nan)


@st.cache_data
def load_periods():
    path = "report/backlog_periods.csv"
    if not os.path.exists(path):
        return pd.DataFrame(columns=["start", "end"])
    return pd.read_csv(path, parse_dates=["start", "end"])


def monthly_table(frame):
    m = frame.copy()
    m["month"] = m["date"].dt.to_period("M")
    g = m.groupby("month")
    n = g["date"].count()
    out = pd.DataFrame(
        {
            "reporting_days": n,
            "avg_in_hhs": g["in_hhs"].mean(),
            "avg_discharge_eff": g["discharge_effectiveness"].mean(),
            "backlog_rate": (g["in_hhs"].last() - g["in_hhs"].first())
            / (n - 1).replace(0, np.nan),
            "stability": g["discharged"].std() / g["discharged"].mean(),
        }
    )
    out = out.replace([np.inf, -np.inf], np.nan)
    out.index = out.index.to_timestamp()
    return out.reset_index().rename(columns={"month": "Month"})


df = load_data()
periods = load_periods()

# ---------------- Title and key findings ----------------
st.title("Care Transition Efficiency & Placement Outcome Analytics")
st.caption(
    "UAC care pipeline: CBP custody → HHS care → sponsor placement. "
    "The data covers Sunday to Thursday reporting days only."
)

st.info(
    "**Key findings (full period, Jan 2023 to Dec 2025)**\n\n"
    "- Children in HHS care rose from about 6,100 (Jun 2023) to about 11,000 "
    "(Dec 2023). The largest build-up was Jul to Aug 2023: +4,013 children (+65.5%).\n"
    "- Care fell sharply between Jan and Mar 2025 to about 2,200 and has stayed "
    "between about 2,000 and 2,500 since.\n"
    "- From March 2025, daily arrivals and discharges both fell to about 3 to 20 "
    "children per reporting day, so efficiency ratios after that reflect very "
    "small flows, not necessarily worse outcomes.\n"
    "- Recorded flows do not fully reconcile with the custody counts, so the data "
    "is used as provided and the number in HHS care is the main measure of load."
)

with st.expander("About this dashboard (definitions and caveats)"):
    st.markdown(
        """
**Purpose.** Measure how efficiently children move through the care pipeline
(CBP custody → HHS care → sponsor placement), find where care builds up, and
track whether outcomes are improving.

**Data.** Daily totals, 12 Jan 2023 to 21 Dec 2025 (720 reporting days). The
data has Sunday to Thursday only (no Saturday, 2 Friday rows), so figures are
per *reporting day*, and 7-day averages cover 7 reporting days.

**Key measures**

| Measure | Formula | Meaning |
|---|---|---|
| Transfer efficiency | transferred ÷ children in CBP custody | Share of children in custody transferred out in a day (can exceed 1) |
| Discharge effectiveness | discharged ÷ children in HHS care | Share of children in HHS care discharged in a day |
| Throughput | discharged ÷ apprehended (7 or 30 reporting days) | Children leaving per child arriving |
| Backlog rate | change in HHS care ÷ reporting days (per month) | Children added (+) or removed (-) per day |
| Stability score | std ÷ mean of daily discharges (per month) | Consistency of discharges; lower is steadier |
| Early-warning tiers | % change in HHS care over 7, 15 and 30 reporting days | Tier 1 watch, Tier 2 confirm, Tier 3 slow growth |

**Caveats.** The recorded flows do not fully reconcile with the changes in
custody counts, so the data is used as provided and the number of children in
HHS care is the main measure of load. Discharge effectiveness and stability
scores from March 2025 are based on very small daily counts and are not
directly comparable with earlier months. The dashboard describes patterns; it
does not explain their causes. Thresholds are adjustable analytical choices.
"""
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

st.sidebar.header("Alert thresholds")
thr_t1 = st.sidebar.slider(
    "Tier 1 watch: care % above 7 reporting days earlier", 1, 20, 5
)
thr_t2 = st.sidebar.slider(
    "Tier 2 confirm: care % above 15 reporting days earlier", 1, 30, 10
)
thr_t3 = st.sidebar.slider(
    "Tier 3 slow growth: care % above 30 reporting days earlier", 1, 40, 10
)
thr_tp = st.sidebar.slider("Throughput below", 0.2, 2.0, 1.0, 0.1)
thr_drop = st.sidebar.slider(
    "Discharge drop (% fall vs previous 7 reporting days)", 10, 60, 30
)

st.sidebar.header("Download")
st.sidebar.download_button(
    "Download selected data (CSV)",
    f.to_csv(index=False),
    file_name="selected_data.csv",
    mime="text/csv",
)

# ---------------- Tabs ----------------
tab_over, tab_bott, tab_eff, tab_month, tab_rec = st.tabs(
    ["Overview", "Bottlenecks", "Efficiency", "Monthly trends",
     "Insights & recommendations"]
)

# ===== Overview =====
with tab_over:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Reporting days", f"{len(f):,}")
    c2.metric("Avg discharged per day", f"{f['discharged'].mean():,.0f}")
    c3.metric("Avg apprehended per day", f"{f['apprehended'].mean():,.0f}")
    c4.metric("Children in HHS care (last day)", f"{f['in_hhs'].iloc[-1]:,.0f}")

    st.subheader("Alerts")
    last = f.iloc[-1]
    st.caption(f"Status on the last selected day: {last['date'].date()}")

    def growth_alert(col, thr, label, days):
        v = last[col]
        if pd.isna(v):
            st.info(f"{label}: not enough history yet.")
        elif v >= thr:
            st.error(f"{label}: care is {v:.1f}% higher than {days} reporting days earlier.")
        else:
            st.success(f"{label}: care change over {days} reporting days is {v:.1f}%.")

    def throughput_alert(col, label):
        v = last[col]
        if pd.isna(v):
            st.info(f"{label}: not available for this day.")
        elif v < thr_tp:
            st.error(f"{label} is {v:.2f}, below {thr_tp:.1f}: fewer discharged than arrived.")
        else:
            st.success(f"{label}: {v:.2f}.")

    a1, a2, a3 = st.columns(3)
    with a1:
        growth_alert("hhs_chg_7", thr_t1, "Tier 1 (watch)", 7)
    with a2:
        growth_alert("hhs_chg_15", thr_t2, "Tier 2 (confirm)", 15)
    with a3:
        growth_alert("hhs_chg_30", thr_t3, "Tier 3 (slow growth)", 30)

    b1, b2, b3 = st.columns(3)
    with b1:
        throughput_alert("throughput_7", "Throughput (7 reporting days)")
    with b2:
        throughput_alert("throughput_30", "Throughput (30 reporting days)")
    with b3:
        v = last["dis_7_chg"]
        if pd.isna(v):
            st.info("Discharge trend: not enough history yet.")
        elif v <= -thr_drop:
            st.error(f"Discharges fell {abs(v):.1f}% against the previous 7 reporting days.")
        else:
            st.success(f"Discharge change vs previous 7 reporting days: {v:.1f}%.")

    counts = pd.DataFrame(
        {
            "Alert": [
                "Tier 1 watch (7 days)",
                "Tier 2 confirm (15 days)",
                "Tier 3 slow growth (30 days)",
                "Throughput (7 days) below threshold",
                "Throughput (30 days) below threshold",
                "Discharge drop",
            ],
            "Reporting days flagged": [
                int((f["hhs_chg_7"] >= thr_t1).sum()),
                int((f["hhs_chg_15"] >= thr_t2).sum()),
                int((f["hhs_chg_30"] >= thr_t3).sum()),
                int((f["throughput_7"] < thr_tp).sum()),
                int((f["throughput_30"] < thr_tp).sum()),
                int((f["dis_7_chg"] <= -thr_drop).sum()),
            ],
        }
    )
    counts["Share of selected days"] = (
        counts["Reporting days flagged"] / len(f) * 100
    ).round(1).astype(str) + "%"
    st.dataframe(counts, hide_index=True)
    note(
        "Whether the last selected day crosses each threshold, and how many "
        "reporting days in the range did. Tier 1 is an early watch signal, "
        "Tier 2 confirms sustained growth, Tier 3 catches slow growth.",
        "Red = threshold crossed, green = not crossed. Move the sliders in the "
        "sidebar to change the thresholds. With the full date range and default "
        "thresholds the tiers flag 97, 81 and 103 reporting days. Alerts "
        "describe the data; they do not explain why. Throughput above 1 is "
        "not evidence that a backlog is clearing.",
    )

    st.subheader("Care pipeline flow (average per reporting day)")
    labels = [
        "Apprehended",
        f"CBP custody (avg {f['in_cbp'].mean():,.0f} in custody)",
        f"HHS care (avg {f['in_hhs'].mean():,.0f} in care)",
        "Sponsor placement",
    ]
    flows = [f["apprehended"].mean(), f["transferred"].mean(), f["discharged"].mean()]
    sankey = go.Figure(
        go.Sankey(
            node=dict(
                label=labels,
                pad=25,
                thickness=20,
                color=["#FFA94D", "#2BB3D6", "#2BB3D6", "#4CD697"],
            ),
            link=dict(
                source=[0, 1, 2],
                target=[1, 2, 3],
                value=flows,
                color=[
                    "rgba(255,169,77,0.45)",
                    "rgba(43,179,214,0.45)",
                    "rgba(76,214,151,0.45)",
                ],
            ),
        )
    )
    sankey.update_layout(
        template="plotly_dark",
        height=320,
        margin=dict(l=10, r=10, t=10, b=10),
        paper_bgcolor="#0B0F14",
        font=dict(color="#E8EEF2"),
    )
    st.plotly_chart(sankey)
    note(
        f"Recorded average daily movements: {flows[0]:,.0f} apprehended, "
        f"{flows[1]:,.0f} transferred to HHS, {flows[2]:,.0f} discharged.",
        "Thicker links mean larger flows. The recorded flows do not fully "
        "reconcile with the custody counts, so this is an overview of recorded "
        "movements, not an exact count of children between stages.",
    )

# ===== Bottlenecks =====
with tab_bott:
    st.subheader("Children in HHS care")
    fig = px.line(
        f,
        x="date",
        y="in_hhs",
        title="Children in HHS care over time",
        labels={"date": "Date", "in_hhs": "Children in HHS care"},
    )
    if show_periods and not periods.empty:
        for _, r in periods.iterrows():
            x0 = max(r["start"], f["date"].min())
            x1 = min(r["end"], f["date"].max())
            if x0 < x1:
                fig.add_vrect(
                    x0=x0, x1=x1, fillcolor="#FFA94D", opacity=0.3, line_width=0
                )
    st.plotly_chart(style(fig))
    pk = f.loc[f["in_hhs"].idxmax()]
    st.markdown(
        f"In the selected range, HHS care peaked at **{pk['in_hhs']:,.0f}** on "
        f"{pk['date'].date()} and was **{f['in_hhs'].iloc[-1]:,.0f}** on the last day."
    )
    note(
        "The number of children in HHS care each reporting day. Orange bands "
        "mark build-up periods (care higher than 7 reporting days earlier for "
        "15 or more reporting days).",
        "Rising line = care is growing. Orange bands show where the growth "
        "periods were. The chart shows when care grew, not why.",
    )

    st.subheader("Arrivals vs discharges")
    if smooth:
        cols = ["apprehended_7", "discharged_7"]
        ttl = "Arrivals vs discharges (7 reporting-day average)"
    else:
        cols = ["apprehended", "discharged"]
        ttl = "Arrivals vs discharges (daily)"
    names = {
        "apprehended_7": "Arrivals (apprehended)",
        "discharged_7": "Discharges",
        "apprehended": "Arrivals (apprehended)",
        "discharged": "Discharges",
    }
    fig2 = px.line(
        f,
        x="date",
        y=cols,
        title=ttl,
        labels={"date": "Date", "value": "Children per reporting day"},
    )
    fig2.for_each_trace(lambda t: t.update(name=names.get(t.name, t.name)))
    st.plotly_chart(style(fig2))
    note(
        "How many children arrive (are apprehended) and how many are "
        "discharged to sponsors, per reporting day.",
        "When the discharge line is above the arrivals line, more children "
        "left than arrived. HHS care does not always follow this, so use the "
        "chart above for the actual load.",
    )

    st.subheader("Throughput: 7 vs 30 reporting days")
    fig4 = px.line(
        f,
        x="date",
        y=["throughput_7", "throughput_30"],
        title="Throughput (discharged ÷ apprehended)",
        labels={"date": "Date", "value": "Discharges per arrival"},
    )
    fig4.for_each_trace(
        lambda t: t.update(
            name="7 reporting days" if t.name == "throughput_7" else "30 reporting days"
        )
    )
    fig4.add_hline(y=1, line_dash="dash", line_color="#FF6B5E")
    st.plotly_chart(style(fig4))
    note(
        "Children leaving per child arriving, over 7 and 30 reporting days.",
        "The 7-day line spikes when arrivals are very low; the 30-day line is "
        "steadier but reacts more slowly. Above 1 means more discharged than "
        "arrived, which is not evidence that a backlog is clearing.",
    )

# ===== Efficiency =====
with tab_eff:
    st.subheader("Efficiency panel")
    if eff_choice == "Transfer efficiency":
        ycol = "transfer_eff_7" if smooth else "transfer_efficiency"
        what = (
            "Transferred ÷ children in CBP custody: the share of children in "
            "custody who were transferred out that day."
        )
        read = (
            "Higher means faster hand-over to HHS. Values can exceed 1 because "
            "custody is a point-in-time count while transfers cover the whole day."
        )
    else:
        ycol = "discharge_eff_7" if smooth else "discharge_effectiveness"
        what = (
            "Discharged ÷ children in HHS care: the share of children in care "
            "who were discharged to a sponsor that day."
        )
        read = (
            "Higher means faster placement. The low values from March 2025 "
            "reflect very small daily flows relative to the number in care, "
            "not necessarily worse placement outcomes."
        )

    fig3 = px.line(
        f,
        x="date",
        y=ycol,
        title=eff_choice + (" (7 reporting-day average)" if smooth else " (daily)"),
        labels={"date": "Date", ycol: eff_choice},
    )
    if eff_choice == "Transfer efficiency":
        fig3.add_hline(y=1, line_dash="dash", line_color="#FF6B5E")
    st.plotly_chart(style(fig3))
    note(what, read)

# ===== Monthly trends =====
with tab_month:
    st.subheader("Monthly outcome trends")
    mt = monthly_table(f)
    m1, m2, m3 = st.tabs(
        ["HHS care and discharge effectiveness", "Backlog rate", "Stability score"]
    )

    with m1:
        t1 = px.line(
            mt,
            x="Month",
            y="avg_in_hhs",
            markers=True,
            title="Average children in HHS care, by month",
            labels={"avg_in_hhs": "Average children in HHS care"},
        )
        st.plotly_chart(style(t1, 320))
        t2 = px.line(
            mt,
            x="Month",
            y="avg_discharge_eff",
            markers=True,
            title="Average discharge effectiveness, by month",
            labels={"avg_discharge_eff": "Average discharge effectiveness"},
        )
        st.plotly_chart(style(t2, 320))
        note(
            "Monthly averages per reporting day of the HHS care level and of "
            "discharge effectiveness.",
            "Use the top chart for how many children were in care and the "
            "bottom chart for how quickly they were discharged. The fall in "
            "discharge effectiveness from March 2025 coincides with very small "
            "daily flows.",
        )

    with m2:
        mt["direction"] = np.select(
            [mt["backlog_rate"] > 0, mt["backlog_rate"] < 0],
            ["Care grew", "Care shrank"],
            default="No change or not available",
        )
        t3 = px.bar(
            mt,
            x="Month",
            y="backlog_rate",
            color="direction",
            color_discrete_map={
                "Care grew": "#FF6B5E",
                "Care shrank": "#4CD697",
                "No change or not available": "#7A8791",
            },
            title="Backlog accumulation rate, by month",
            labels={"backlog_rate": "Change in HHS care per reporting day"},
        )
        st.plotly_chart(style(t3))
        note(
            "How much HHS care grew or shrank per reporting day in each month.",
            "Red bars: care grew. Green bars: care shrank. It uses the first "
            "and last day of each month, so partial months and unusual end "
            "days can distort it.",
        )

    with m3:
        t4 = px.line(
            mt,
            x="Month",
            y="stability",
            markers=True,
            title="Outcome stability score, by month",
            labels={"stability": "Std ÷ mean of daily discharges"},
        )
        st.plotly_chart(style(t4))
        note(
            "How much daily discharges vary within each month, relative to "
            "their average.",
            "Lower means steadier discharges. Values from March 2025 rest on "
            "small daily counts and are not directly comparable with earlier "
            "months.",
        )

    st.caption(
        "Months at the start or end of the selected range may cover only a few "
        "reporting days and are less reliable."
    )

# ===== Insights & recommendations =====
with tab_rec:
    st.subheader("Insights")
    st.caption(
        "Based on the full period (Jan 2023 to Dec 2025). This tab does not "
        "change with the date range."
    )
    st.markdown(
        """
| # | Insight | Evidence | Confidence |
|---|---|---|---|
| 1 | HHS care grew in large, identifiable build-ups, mostly in 2023 | Jul to Aug 2023: +4,013 children (+65.5%) over 40 reporting days. Nov to Dec 2023: +2,089 (+22.5%) over 32 days. Peak about 11,400 in Dec 2023 | High |
| 2 | Each major build-up was followed by a fall | Care fell to about 8,000 within weeks of the Dec 2023 peak, and to about 2,200 by Mar 2025 | High |
| 3 | Discharges and arrivals moved closer during 2024 | Discharges fell from about 295 a day (Jan 2024) to about 166 (Dec 2024); arrivals stayed at 95 to 158. Days with arrivals above discharges rose from 0 to 10% (2023) to 30 to 50% in several months of 2024 | Medium: the pattern is clear, the reason is unknown |
| 4 | Arrivals and discharges both fell sharply in early 2025 | Arrivals: about 158 a day (Dec 2024), 60 (Jan), 16 (Feb), then 3 to 12. Discharges: 151 (Jan), 61 (Feb), 14 (Mar), then 8 to 19. Care settled at 2,000 to 2,500 | High for the pattern, none for the cause |
| 5 | Discharges differed by weekday before March 2025 | Sunday 288 and Thursday 277 against Tuesday 183 per day; same ranking in discharge effectiveness (0.039 and 0.036 vs 0.024) | Medium: daily values overlap heavily |
| 6 | Short-window throughput is unreliable when arrivals are low | 7-day throughput exceeded 5 on 36 reporting days (maximum 13.8); the 30-day version on 1 day (maximum 5.1) | High |
| 7 | Discharge consistency was steady until early 2025 | Stability score 0.16 to 0.29 until Jan 2025, then 0.74 to 0.88 in Feb to Mar 2025 | Medium: later values rest on small counts |
"""
    )

    st.subheader("Recommendations")
    st.caption(
        "Limited to monitoring, investigation, reporting and data improvements. "
        "The data describes what happened, not why, so none assumes a cause."
    )

    with st.expander("R1. Monitor HHS care with a three-tier early warning"):
        st.markdown(
            """
- **Tiers:** Tier 1 watch (care at least 5% above its level 7 reporting days
  earlier), Tier 2 confirm (10% over 15 days), Tier 3 slow growth (10% over 30 days).
- **Evidence:** Tier 1 would have fired on day 2 of both major 2023 build-ups,
  with about 98% and 91% of the eventual rise still ahead. Over 720 reporting
  days it fired on 97 (68% inside identified build-ups, 32% outside), Tier 2 on
  81 (79% inside) and Tier 3 on 103 (76% inside). Tier 2 is the most selective
  but slower; Tier 3 caught two small 2025 periods the others largely missed
  but fires late.
- **Limits:** retrospective check on the data used to define the build-ups, not
  an independent test. Thresholds are analytical choices. Alerts show that care
  is growing, not why.
"""
        )

    with st.expander("R2. Review whether discharge processing varies across the week, starting with Tuesday"):
        st.markdown(
            """
- **Evidence:** before March 2025, average daily discharges were 183 on Tuesday
  against 288 on Sunday and 277 on Thursday. From March 2025 daily counts (8 to
  15) are too small to show a reliable pattern.
- **Action:** compare discharges by weekday each quarter.
- **Limits:** a tendency in the averages; the data cannot say why.
"""
        )

    with st.expander("R3. Report throughput over 30 reporting days, beside the 7-day value and absolute counts"):
        st.markdown(
            """
- **Evidence:** 7-day throughput exceeded 5 on 36 reporting days (maximum 13.8);
  the 30-day version on 1 day (maximum 5.1), with a standard deviation of 0.87
  against 1.59 and almost the same median (1.65 vs 1.68).
- **Limits:** a 30-day window reacts more slowly. Throughput above 1 is not
  evidence of backlog clearing.
"""
        )

    with st.expander("R4. Use volume-aware indicators and review thresholds when volumes change sharply"):
        st.markdown(
            """
- **Evidence:** discharge effectiveness fell from about 0.03 to about 0.005 from
  March 2025 as daily discharges fell from about 150 to 8 to 19.
- **Action:** show absolute counts beside ratios; re-set thresholds when the
  care level moves by 50% or more.
"""
        )

    with st.expander("R5. Close the data gaps so process speed can be measured directly"):
        st.markdown(
            """
- **Evidence:** no Saturday data, 2 Friday rows, 6 gaps of 5 or more days, and
  daily totals only, so length of stay and a weekday-versus-weekend comparison
  cannot be measured.
- **Action:** report every calendar day (or document why days are absent) and
  add entry and exit dates per child. Needs the data owner's agreement.
"""
        )

st.divider()
st.caption(
    "Data: daily UAC program totals as provided for this project. Figures are "
    "per reporting day (Sunday to Thursday). This dashboard describes patterns "
    "in the data and does not explain their causes."
)