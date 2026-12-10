# Care-Transition-Efficiency-Placement-Outcome-Analytics

Process-efficiency analytics of the UAC care pipeline (CBP → HHS → sponsor placement) with a Streamlit dashboard to detect backlogs and track discharge outcomes.

# Care Transition Efficiency & Placement Outcome Analytics

> A process-efficiency analysis of the UAC (Unaccompanied Alien Children) care pipeline, covering CBP custody, HHS care, and sponsor placement, with an interactive Streamlit dashboard.

---

## Table of Contents

1. [Project Overview](#project-overview)
2. [Background and Context](#background-and-context)
3. [Problem Statement](#problem-statement)
4. [Objectives](#objectives)
5. [Dataset Description](#dataset-description)
6. [Care Pipeline Model](#care-pipeline-model)
7. [Key Performance Indicators](#key-performance-indicators)
8. [Analytical Methodology](#analytical-methodology)
9. [Streamlit Dashboard](#streamlit-dashboard)
10. [Project Structure](#project-structure)
11. [Installation and Usage](#installation-and-usage)
12. [Key Findings](#key-findings)
13. [Recommendations](#recommendations)
14. [Limitations](#limitations)
15. [Deliverables](#deliverables)
16. [Tech Stack](#tech-stack)
17. [Future Scope](#future-scope)
18. [Author](#author)

---

## Project Overview

This project reframes the UAC dataset from a **capacity-monitoring lens** to a **process-efficiency and outcome-evaluation lens**.

Instead of only asking _"How many children are in care?"_, it asks _"How well and how fast are children moving through care to a safe home?"_

The analysis models the system as a flow pipeline, measures how efficiently children move between stages, identifies where and when backlogs form, and evaluates whether placement outcomes are improving or deteriorating over time.

---

## Background and Context

The UAC Program operates as a **multi-stage care and reunification pipeline**, not just a healthcare system. The pipeline has four phases:

1. **Apprehension and CBP custody**: Children who cross the border without a parent or guardian are apprehended and held temporarily by U.S. Customs and Border Protection (CBP).
2. **Transfer to HHS care**: Children are transferred to the U.S. Department of Health and Human Services (HHS).
3. **Medical screening, sheltering, and case management**: HHS provides shelter, medical checks, and a case worker.
4. **Discharge and reunification**: Children are released to a vetted sponsor, usually a relative.

From a policy and humanitarian perspective, the **speed, continuity, and reliability** of this pipeline are as critical as its capacity. Prolonged stays, in CBP facilities in particular, are undesirable for child welfare and costly for the system.

---

## Problem Statement

Aggregate counts of children in custody are regularly monitored, but **process efficiency metrics are largely absent**. Key unanswered questions include:

- How efficiently are children transferred from CBP to HHS?
- Are discharges keeping pace with inflows?
- When and where do care backlogs accumulate?
- Are placement outcomes improving or deteriorating over time?

Without structured transition analytics, system bottlenecks remain hidden.

---

## Objectives

**Primary objectives**

- Measure the efficiency of CBP → HHS transitions
- Evaluate discharge and sponsor placement outcomes
- Identify delays and process bottlenecks

**Secondary objectives**

- Support faster reunification
- Improve case management workflows
- Inform policy-level process reforms

---

## Dataset Description

The dataset contains **one row per reporting day**.

| Column                                         | Description                   | Type       |
| ---------------------------------------------- | ----------------------------- | ---------- |
| Date                                           | Reporting date                | Time index |
| Children apprehended and placed in CBP custody | Daily intake volume           | Flow       |
| Children in CBP custody                        | Active CBP care load          | Stock      |
| Children transferred out of CBP custody        | Flow into the HHS system      | Flow       |
| Children in HHS Care                           | Active HHS care load          | Stock      |
| Children discharged from HHS Care              | Successful sponsor placements | Flow       |

**Stock** columns show how many children are present at a point in time. **Flow** columns show how many moved during the day. Most of the analysis compares flows against stocks.

---

## Care Pipeline Model

```
 Apprehended        Transferred            Discharged
     │                   │                     │
     ▼                   ▼                     ▼
 [ CBP Custody ] ───► [ HHS Care ] ───► [ Sponsor Placement ]
   (stock)              (stock)
```

Daily movements between the stages are tracked to understand where the system speeds up, slows down, or accumulates unresolved cases.

---

## Key Performance Indicators

| KPI                               | Formula / Definition                                            | What it tells us                                                                        |
| --------------------------------- | --------------------------------------------------------------- | --------------------------------------------------------------------------------------- |
| **Transfer Efficiency Ratio**     | Transfers ÷ Children in CBP custody                             | How quickly CBP hands children over to HHS                                              |
| **Discharge Effectiveness Index** | Discharges ÷ Children in HHS care                               | How effectively children are placed with sponsors                                       |
| **Pipeline Throughput**           | Total exits ÷ Total entries                                     | Whether the system is keeping pace with intake (below 1 means the system is filling up) |
| **Backlog Accumulation Rate**     | Entries − Exits                                                 | Severity of delays; sustained positive values indicate a growing backlog                |
| **Outcome Stability Score**       | Variability (e.g. coefficient of variation) of daily discharges | Consistency and reliability of placement outcomes                                       |

---

## Analytical Methodology

### 1. Data Cleaning and Preparation

- Renamed long column headers to short, consistent names
- Converted the date column to datetime and sorted chronologically
- Converted numeric columns (removing thousands separators where present)
- Checked for and handled missing values, duplicates, and implausible values
- Checked for missing calendar dates

### 2. Exploratory Data Analysis (EDA)

- Time-series plots of every column
- Summary statistics and distributions
- Identification of trends, spikes, and outliers

### 3. Care Pipeline Modeling

- Defined the stages: CBP custody → HHS care → Sponsor placement
- Tracked daily movements between stages

### 4. Transition Efficiency Metrics

- Calculated the Transfer Efficiency Ratio, Discharge Effectiveness, and Pipeline Throughput
- Applied rolling averages (7-day and 30-day) to reduce daily noise

### 5. Backlog and Delay Identification

- Compared inflow against successful exits
- Identified sustained imbalance periods (consecutive days where entries exceeded exits)
- Detected accumulation of unresolved cases

### 6. Temporal and Pattern Analysis

- Weekday vs weekend transition speed
- Month-over-month placement trends
- Identification of prolonged stagnation periods

### 7. Outcome Stability Analysis

- Variability in discharge performance
- Consistency of placement outcomes
- Detection of sudden drops in reunification success

---

## Streamlit Dashboard

The dashboard turns the analysis into a live, interactive tool.

**Core modules**

- **Care Pipeline Flow Visualization**: the CBP → HHS → Sponsor flow with key numbers
- **Transfer and Discharge Efficiency Panels**: trends of the efficiency ratios
- **Bottleneck Detection Charts**: inflow vs outflow with backlog periods highlighted
- **Outcome Trend Analysis**: monthly placement trends and stability

**User capabilities**

- Date range selection
- Ratio-based metric toggles
- Threshold-based visual alerts (for example, a warning when throughput stays below a chosen level)

---

## Project Structure

```
care-transition-analytics/
│
├── data/
│   ├── raw_data.csv            # original dataset
│   └── cleaned_data.csv        # cleaned dataset
│
├── notebooks/
│   ├── 01_data_cleaning.ipynb
│   ├── 02_eda.ipynb
│   └── 03_metrics_and_analysis.ipynb
│
├── app.py                      # Streamlit dashboard
│
├── report/
│   ├── research_paper.pdf
│   └── executive_summary.pdf
│
├── requirements.txt
└── README.md
```

_Adjust the file names above to match your actual repository._

---

## Installation and Usage

**1. Clone the repository**

```bash
git clone https://github.com/<your-username>/care-transition-analytics.git
cd care-transition-analytics
```

**2. (Optional) Create a virtual environment**

```bash
python -m venv venv
source venv/bin/activate      # on Windows: venv\Scripts\activate
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Run the dashboard**

```bash
streamlit run app.py
```

The app opens in your browser at `http://localhost:8501`.

---

## Key Findings

> _Fill this section in after completing your analysis. Use specific numbers from your results._

- **Transfer efficiency:** [e.g. average transfer efficiency and how it changed over time]
- **Discharge effectiveness:** [e.g. average discharge effectiveness and any notable trend]
- **Backlog periods:** [e.g. the longest sustained period where entries exceeded exits, with dates]
- **Weekday vs weekend:** [e.g. whether transfers or discharges slow on weekends]
- **Outcome stability:** [e.g. variability of discharges and any sudden drops]

---

## Recommendations

> _Base these on your actual findings. Examples of the kind of recommendation to write:_

- [Process change linked to a specific bottleneck you found]
- [Staffing or scheduling suggestion linked to your weekday/weekend result]
- [Monitoring suggestion, such as tracking throughput as a standing KPI with alert thresholds]

---

## Limitations

- The dataset contains **daily aggregate totals**, not records for individual children. The exact time any one child spent in each stage cannot be measured.
- The efficiency ratios are therefore **proxies** for process speed, not precise durations.
- Missing calendar days (such as weekends or holidays) may affect weekday vs weekend comparisons.
- The analysis shows _where_ delays appear in the data but cannot explain their root causes without case-level or operational data.

---

## Deliverables

1. **Research paper**: EDA, insights, and recommendations
2. **Streamlit dashboard**: live analytics
3. **Executive summary**: a short, non-technical summary for government stakeholders

---

## Tech Stack

- **Language:** Python
- **Data handling:** pandas, NumPy
- **Visualization:** Plotly / Matplotlib
- **Web application:** Streamlit

---

## Future Scope

- Incorporate case-level data to measure exact length of stay
- Add forecasting of inflows and backlog risk
- Add automated alerts when throughput drops below a threshold
- Compare efficiency across regions or facilities if the data becomes available

---

## Author

**Shreya**
B.Tech (AIML), Universal SkillTech University

Project completed as part of the Unified Mentor program.


