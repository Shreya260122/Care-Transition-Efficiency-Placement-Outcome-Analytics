# Care Transition Efficiency & Placement Outcome Analytics

An analysis of how efficiently unaccompanied children move through the US care pipeline (**CBP custody → HHS care → sponsor placement**), with an interactive Streamlit dashboard.

**Live dashboard:** https://care-transition-efficiency-placement-outcome-analytics-kqu8js5.streamlit.app/ 

[Dashboard overview] <img width="1915" height="988" alt="Screenshot 2026-12-26 194900" src="https://github.com/user-attachments/assets/7c4568c8-6138-452b-9770-191ec7eaf8ef" />



---

## Table of Contents
1. [Why this project](#why-this-project)
2. [Data](#data)
3. [What was done](#what-was-done)
4. [Key findings](#key-findings)
5. [Recommendations](#recommendations)
6. [KPIs](#kpis)
7. [Dashboard](#dashboard)
8. [Repository structure](#repository-structure)
9. [How to run](#how-to-run)
10. [Assumptions and limitations](#assumptions-and-limitations)
11. [Deliverables](#deliverables)
12. [Tech stack](#tech-stack)
13. [Author](#author)

---

## Why this project

Counts of children in custody are tracked, but how fast and how reliably children move from one stage to the next is not. Without process metrics, delays and build-ups stay hidden. This project reframes the data from *capacity monitoring* to *process efficiency and outcome evaluation*:

- How efficiently are children transferred from CBP to HHS?
- Are discharges keeping pace with arrivals?
- When do care backlogs build up?
- Are placement outcomes improving or getting worse?

## Data

Daily program totals, **12 January 2023 to 21 December 2025**, 720 reporting days after cleaning.

| Column | Meaning |
|---|---|
| Date | Reporting date |
| Children apprehended and placed in CBP custody | Daily intake |
| Children in CBP custody | Children in custody that day (a count) |
| Children transferred out of CBP custody | Daily transfers into the HHS system |
| Children in HHS Care | Children in care that day (a count) |
| Children discharged from HHS Care | Daily placements with sponsors |

Important features of this dataset:
- It covers **Sunday to Thursday only** (no Saturday, 2 Friday rows), so all figures are *per reporting day* and 7-day windows cover 7 reporting days.
- It contains daily totals, not case records, so length of stay cannot be measured directly.
- The recorded flows do not fully reconcile with the changes in the custody counts. The data is used as provided, and the **number of children in HHS care is the main measure of load**.

## What was done

1. **Cleaning and validation.** 450 fully blank rows removed (1,170 → 720), columns renamed, dates and a text-formatted column converted, checks for missing values, duplicates and negatives, and documentation of 355 missing calendar days and 6 gaps of 5+ days.
2. **Metrics.** Transfer efficiency, discharge effectiveness, throughput and backlog, verified by hand; two days with zero apprehensions left blank rather than set to zero.
3. **Bottleneck detection.** HHS build-up periods (care above its level 7 reporting days earlier for 15+ reporting days), slow-moving periods, and sudden drops in discharges.
4. **Patterns.** Day-of-week comparison (Sunday to Thursday) for two periods, monthly trends, and stability scores.
5. **Early-warning evaluation.** Three alert tiers tested against the identified build-up periods.
6. **Dashboard.** Streamlit app with every module in the project brief.

## Key findings

- **HHS care built up in large, identifiable episodes, mostly in 2023.** The largest was July to August 2023 (+4,013 children, +65.5% over 40 reporting days), followed by November to December 2023 (+2,089, +22.5%). Care peaked at about 11,400 in December 2023.
- **Each major build-up was followed by a fall.** Care dropped to about 8,000 within weeks of the December 2023 peak, and to about 2,200 by March 2025.
- **A sharp change occurred in early 2025.** Arrivals fell from about 158 a day (December 2024) to 60, 16, then 3 to 12; discharges fell from 151 (January) to 61, 14, then 8 to 19. Care settled at about 2,000 to 2,500.
- **Ratios after March 2025 reflect very small flows.** Discharge effectiveness fell from about 0.03 to about 0.005, but this is not evidence of worse placement outcomes.
- **Discharges varied by weekday before March 2025.** Sunday (288) and Thursday (277) were higher than Tuesday (183) on average. The pattern is a tendency in the averages; daily values overlap heavily, and no cause is claimed.
- **Short-window throughput is unreliable when arrivals are low.** The 7-day value exceeded 5 on 36 reporting days (maximum 13.8) against 1 day (maximum 5.1) for the 30-day value.
- **Discharges were steady until early 2025** (stability score 0.16 to 0.29), then became more variable as volumes fell.

All findings describe patterns in the data. None claims a cause.

## Recommendations

Limited to monitoring, investigation, reporting and data improvements, since the data shows what happened and not why.

| # | Recommendation |
|---|---|
| R1 | Monitor HHS care with a three-tier early warning: Tier 1 (5% over 7 reporting days) to watch, Tier 2 (10% over 15) to confirm, Tier 3 (10% over 30) for slow growth |
| R2 | Review whether discharge processing varies across the week, starting with Tuesday |
| R3 | Report throughput over 30 reporting days beside the 7-day value and absolute counts |
| R4 | Use volume-aware indicators and review thresholds when volumes change sharply |
| R5 | Close the data gaps (report every calendar day; add entry and exit dates per child) |

**Evidence for R1.** Tier 1 would have fired on day 2 of both major 2023 build-ups, with about 98% and 91% of the rise still ahead. Of 720 reporting days, Tier 1 fired on 97 (68% inside identified build-ups), Tier 2 on 81 (79%) and Tier 3 on 103 (76%). This is a retrospective check on the data used to define the build-ups, not an independent test.

## KPIs

| KPI | Definition |
|---|---|
| Transfer Efficiency Ratio | transferred ÷ children in CBP custody (can exceed 1: custody is a point-in-time count) |
| Discharge Effectiveness Index | discharged ÷ children in HHS care |
| Pipeline Throughput | discharged ÷ apprehended over 7 or 30 reporting days |
| Backlog Accumulation Rate | change in HHS care per reporting day, by month |
| Outcome Stability Score | standard deviation ÷ mean of daily discharges, by month (lower is steadier) |

The last two are definitions chosen for this project.

## Dashboard

Built with Streamlit and Plotly, in a dark theme. Five tabs:

| Tab | Contents |
|---|---|
| Overview | Summary cards, alerts, alert counts, pipeline flow diagram |
| Bottlenecks | HHS care with build-up periods, arrivals vs discharges, throughput over 7 and 30 reporting days |
| Efficiency | Transfer efficiency or discharge effectiveness (toggle) |
| Monthly trends | Care and discharge effectiveness, backlog rate, stability score |
| Insights & recommendations | The findings and recommendations above |

**Controls:** date range, metric toggle, 7-day average toggle, shading of build-up periods, adjustable alert thresholds, CSV download of the selected data. Every chart has a "What it shows / How to read it" note. On the full date range with default thresholds, the alert table shows 97, 81 and 103 flagged reporting days for Tiers 1, 2 and 3, matching the notebook analysis.

## Repository structure

```
├── app.py                         # Streamlit dashboard
├── .streamlit/config.toml         # Dark theme
├── requirements.txt               # Dashboard dependencies
├── data/
│   ├── raw_data.csv               # Original file
│   ├── cleaned_data.csv           # After cleaning (720 rows)
│   └── metrics_data.csv           # With all metric columns (used by the app)
├── notebooks/
│   ├── 01_data_cleaning.ipynb
│   ├── 02_metrics.ipynb
│   └── 03_patterns.ipynb
├── report/
│   ├── notes.md                   # Working notes: methods, results, assumptions
│   ├── backlog_periods.csv        # HHS build-up periods (used by the app)
│   ├── *.csv                      # Supporting tables (monthly KPIs, weekday, stability, stagnation, alerts)
│   └── figures/                   # Charts used in the report
└── README.md
```

*[Adjust file names to match your repository.]*

## How to run

**Dashboard**
```bash
git clone https://github.com/Shreya260122/Care-Transition-Efficiency-Placement-Outcome-Analytics.git
cd Care-Transition-Efficiency-Placement-Outcome-Analytics
pip install -r requirements.txt
python -m streamlit run app.py
```
The app opens at `http://localhost:8501`.

**Notebooks** additionally need `pip install matplotlib notebook`; then run `python -m notebook` and open the files in `notebooks/` in order. Use *Kernel → Restart & Run All* to reproduce the results.

## Assumptions and limitations

| Item | Choice or limit |
|---|---|
| Reporting days | Sunday to Thursday only. A weekday-versus-weekend comparison is not possible, so Sunday to Thursday are compared (Friday, 2 rows, excluded) |
| Rolling windows | 7 or 30 reporting days, not calendar days |
| Build-up period | 15+ reporting days where care exceeded its level 7 reporting days earlier; "major" means a rise of 20% or more |
| Sudden drop | 7-day average discharges at least 30% below the previous 7 days |
| Slow-moving period | No 20-day window with a range over 10% of the mean; runs of 20+ rows |
| Period split | 1 March 2025, chosen from the monthly chart |
| Reconciliation | Recorded flows do not fully reconcile with custody counts; data used as provided |
| Causes | Not determined. The data shows when changes happened, not why |
| Alert evaluation | Retrospective, on the same data used to define the build-up periods |
| Thresholds | Analytical choices, adjustable in the dashboard |
| Case-level analysis | Not possible: only daily totals are available |

## Deliverables

| Deliverable | Link |
|---|---|
| Streamlit dashboard | https://care-transition-efficiency-placement-outcome-analytics-kqu8js5.streamlit.app/  |
| Research paper | https://drive.google.com/file/d/1PQQjgshi1uhN3x_OgypoXvvqk0IRCkEA/view?usp=sharing  |
| Executive summary | [add link, e.g. report/executive_summary.pdf] |

## Tech stack

Python, pandas, NumPy, Matplotlib, Plotly, Streamlit, Jupyter, Git and GitHub.

## Author

**Shreya**
B.Tech (AIML), Universal SkillTech University
Project completed as part of the Unified Mentor program.
