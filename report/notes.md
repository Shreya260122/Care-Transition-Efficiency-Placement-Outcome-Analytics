# Report Notes

## Data Cleaning

- Raw file: 1,170 rows; 450 fully blank rows removed, leaving 720.
- Date range: 12 Jan 2023 to 21 Dec 2025; 355 missing calendar days.
- Data appears for Sunday to Thursday. Saturday has no rows, Friday has 2
  (13 Sep 2024, 11 Apr 2025). A weekday vs weekend comparison is not possible.
- 6 gaps of 5+ days (longest: 10 days at the start of the file).
- Columns renamed; date converted to datetime; "Children in HHS Care"
  converted from text to numeric.
- No negative values, no duplicate dates, dates in order.             


## Day 3: Metrics, Reconciliation and HHS Build-up Periods

**Data:** 720 reporting days (12 Jan 2023 to 21 Dec 2025). The file covers Sunday to Thursday only (Saturday absent, Friday has 2 rows), so all figures are per reporting day, not per calendar day, and rolling windows span 7 reporting days.

### 1. Metrics created
- Transfer efficiency = transferred ÷ in_cbp
- Discharge effectiveness = discharged ÷ in_hhs
- Throughput = discharged ÷ apprehended
- Backlog = apprehended − discharged

Formulas were verified by hand (19 Jun 2023: 11 ÷ 51 = 0.2157). Throughput was undefined on 2 days with zero apprehensions (15 Jul and 10 Aug 2025) and was left blank, not set to 0. Transfer efficiency can exceed 1 because in_cbp is a point-in-time count while transfers cover the whole day.

### 2. Results

| Metric | Mean | Median | Min | Max |
|---|---|---|---|---|
| Transfer efficiency | 0.69 | 0.70 | 0.00 | 2.30 |
| Discharge effectiveness | 0.024 | 0.026 | 0.00 | 0.066 |
| Throughput | 2.50 | 1.78 | 0.00 | 21.38 |
| Backlog (children/day) | −79.9 | −48.5 | −447 | +121 |

- Backlog was positive on 128 of 720 reporting days (about 18%).
- Children in HHS care fell from 6,566 to 2,484 over the period.
- Four reporting days had zero flow (zero transfers on 17 Mar, 9 Jul and 16 Jul 2025; zero discharges on 30 Nov 2025). They were kept as valid observations and the cause is unknown.

### 3. Throughput spikes
- **17 Jul 2025 (13.8):** In the 7-day window, 11 children were apprehended and 152 discharged. Daily discharges (10 to 39) were in line with the rest of July, so the spike reflects a very small number of apprehensions (0 to 3 per day), not an increase in discharges.
- **6 to 7 Feb 2023 (about 11.4):** The window had 150 apprehended and 1,724 discharged. Discharges in Jan to Feb 2023 (median 231.5) were moderately above the overall median (181), and apprehensions were low relative to discharges (11 to 34 per day) before rising to 93 to 124 per day on 8 to 9 Feb, after which throughput fell. The spike reflects low arrivals more than unusually high discharges.
- Short-window throughput is unreliable when arrivals are low, so discharges and the HHS care level are better indicators of system performance.

### 4. Reconciliation checks
- The daily change in HHS care correlates weakly with transferred − discharged (r = 0.33; 0.22 on consecutive days). The CBP equivalent is stronger (r = 0.60).
- Totals do not reconcile: HHS −32,212 vs actual change −4,082; CBP −25,304 vs actual −35.
- Discharges exceed apprehensions by about 57,500, while combined CBP and HHS custody fell by only about 4,100. The data cannot explain the difference.
- Therefore HHS care level (in_hhs) is used as the main measure of HHS load, and throughput above 1 is not read as evidence of backlog clearing.

### 5. HHS build-up periods
Runs of 15+ reporting days where care exceeded its level 7 reporting days earlier. "Major" means a rise of 20% or more (an analytical choice).

| Period | Rise | % | Size |
|---|---|---|---|
| 4 Jul to 31 Aug 2023 | 6,127 → 10,140 | 65.5 | Major |
| 6 Nov to 21 Dec 2023 | 9,286 → 11,375 | 22.5 | Major |
| 26 Nov to 26 Dec 2024 | 5,826 → 6,707 | 15.1 | Minor |
| 27 Aug to 3 Nov 2025 | 1,988 → 2,269 | 14.1 | Minor |
| 5 to 27 Sep 2023 | 10,142 → 11,017 | 8.6 | Minor |
| Four others (2024 and 2025) | +183 to +365 | 6 to 9 | Minor |

The largest build-ups were in 2023, and HHS care peaked near 11,400 in December 2023. Each major rise was followed by a fall. The 2025 rises were small in absolute terms (+183 to +281 children). Period dates are approximate and no causes are claimed.

![HHS care with build-up periods shaded](figures/hhs_buildup_periods.png)

### 6. Limitations
Daily totals only (no individual case data), no Friday or Saturday data, flows that do not reconcile with custody counts, and analytical choices (20% threshold, 15-day minimum run).

## Day 4: Day-of-Week Patterns

**Objective:** Check whether transfers, discharges and efficiency differ by day of the week.

**Data scope:** 720 reporting days (12 Jan 2023 to 21 Dec 2025). The file has no Saturday data and only 2 Friday rows (13 Sep 2024, 11 Apr 2025). Friday was excluded because 2 rows cannot represent a day, so the comparison covers **Sunday to Thursday only**. A weekday vs weekend comparison is not possible.

**Method:** Rows were grouped by weekday and the mean and median of transfers, discharges, transfer efficiency and discharge effectiveness were calculated. The standard deviation, minimum and maximum of daily discharges were also checked.

### Results

| Weekday | Reporting days | Avg discharged | Median discharged | Std | Min | Max | Discharge effectiveness |
|---|---|---|---|---|---|---|---|
| Sunday | 130 | 206 | 231 | 147.5 | 0 | 493 | 0.028 |
| Monday | 145 | 158 | 174 | 107.2 | 4 | 388 | 0.022 |
| Tuesday | 149 | 136 | 145 | 94.6 | 6 | 332 | 0.019 |
| Wednesday | 147 | 166 | 174 | 113.9 | 2 | 393 | 0.023 |
| Thursday | 147 | 206 | 213 | 145.7 | 2 | 505 | 0.028 |

![Weekday pattern](figures/weekday_pattern.png)

### Findings
- **Discharges differ by weekday.** Sunday and Thursday are highest (about 206 per day) and Tuesday is lowest (about 136), a gap of roughly 70 children per day.
- **The pattern holds after normalising.** Discharge effectiveness (discharges ÷ children in HHS care) shows the same ranking (0.028 on Sunday and Thursday, 0.019 on Tuesday). The pattern is therefore not only a side effect of HHS care levels falling over the three years.
- **Transfers show almost no weekday pattern.** Average daily transfers range only from 124 to 133, and average transfer efficiency from 0.66 to 0.73 (highest on Thursday).
- **Daily values vary widely.** Within every weekday, discharges range from near 0 to over 300, and the standard deviation is about 70% of the mean. The weekday pattern is a tendency in the averages, not a rule for individual days. A rough check (std ÷ √days gives about 8 to 13 for each average) suggests the Sunday vs Tuesday gap is larger than random noise. It is not a formal test.

### Caution
Sunday and Thursday, the two highest days, sit next to the missing Friday and Saturday. The pattern may reflect a real working rhythm or how counts are reported, and the data cannot tell which. No cause is claimed.

### Limitations
Daily totals only (no case-level data), Friday and Saturday absent, and the weekday averages ignore the long-term trend in HHS care.

### Pending
Month-by-month trends (monthly average discharges, efficiency and HHS care level) are not yet done and will be added next.

**Files:** `notebooks/03_patterns.ipynb`, `report/weekday_summary.csv`, `report/figures/weekday_pattern.png`  


## Slow-moving periods in HHS care
- Definition: no 20-reporting-day window in which the care level moved by
  more than 10% (range / mean); runs of at least 20 rows, overlapping runs
  merged. Thresholds are analytical choices. Because the rule applies per
  window, slow drift can accumulate within a period (spreads of 8.9%-23.4%).
- Eight periods were found, covering about 75% of reporting days, so
  slow-moving is the usual state of the data; the notable events are the
  rapid changes (the 2023 rise and the 2025 fall).
- Longest before 2025: 14 Jul 2024-2 Jan 2025 (118 reporting days, 172
  calendar days), level about 6,120 (5,664-6,707).
- Longest overall: 2 Mar-21 Dec 2025 (about 197 reporting days in two
  adjoining periods), level about 2,200-2,300 (1,972-2,528). Discharges
  averaged 11-13/day and apprehensions 7-8/day, so this is a low-volume
  plateau, not evidence of a blockage.
- In all periods before 2025 discharges exceeded apprehensions while the
  level stayed roughly flat (for example 337 vs 116 per day in Sep-Nov 2023),
  consistent with the reconciliation gap. A slow-moving level means flows
  balanced, not necessarily that the system was stuck.
- Figure: figures/stagnation_periods.png; table: stagnation_periods.csv   

## Sudden drops in discharges
- Episode = 7-reporting-day average of discharges at least 30% below the
  previous 7-reporting-day average (30% and 7 days are analytical choices).
  This measures discharge volume, not a placement success rate.
- Main event: a staircase fall from late Jan to Mar 2025 (28-29 Jan -31%,
  11-12 Feb -37%, 17 Feb-2 Mar -74%, 16-31 Mar -76%). The 7-day average fell
  from about 117 to 3.7 children per reporting day.
- Only one flagged day between Jan 2023 and Jan 2025 (9 Apr 2024, -32%).
- Eight single-day flags after Mar 2025 occurred at 7-day averages of 5-16
  children, where a 30% change is 2-5 children; treated as noise.
- No episode begins right after the longest data gaps. Apprehensions had
  begun falling before the drop; the cause cannot be determined from the data.
- Figure: figures/sudden_drops.png; table: discharge_drop_episodes.csv  



## Dashboard (in progress)
- Built with Streamlit and Plotly (app.py); reads data/metrics_data.csv.
- Date range filter in the sidebar; summary cards (reporting days, average
  discharged and apprehended per day, HHS care on the last selected day).
- Charts: children in HHS care over time; arrivals vs discharges
  (7-reporting-day averages).
- The page states that the data covers Sunday to Thursday reporting days
  only.   


  ## Dashboard
- Built with Streamlit and Plotly (app.py); reads data/metrics_data.csv and
  report/backlog_periods.csv.
- Sidebar: date range, toggle to shade HHS build-up periods, choice of
  efficiency metric, toggle for 7-reporting-day averages.
- Panels: summary cards; care pipeline snapshot (average daily apprehended,
  in CBP, transferred, in HHS, discharged); HHS care bottleneck view with
  build-up periods; arrivals vs discharges; efficiency panel.
- Captions state the main caveats: Sunday-Thursday data only, flows do not
  fully reconcile with custody counts, transfer efficiency can exceed 1.
- Threshold alerts are added on Day 8.  


- Threshold alerts (sidebar sliders): HHS care growth (default 5% above 7
  reporting days earlier), throughput below 1.0 (7 reporting days), and
  discharge drop (default 30% fall vs previous 7 reporting days). Alerts show
  the status on the last selected day plus a count of flagged reporting days.
  Thresholds are analytical choices and alerts do not explain causes.
- Testing: with default thresholds on the full range the discharge-drop count
  matches the Day 5 episodes (about 35 reporting days).  


  # Notes: KPI definitions, data quality, assumptions and weekday pattern by period

## 1. Data-use decision
- The dataset is used as provided, following mentor guidance. Recorded flows
  (apprehended, transferred, discharged) do not fully reconcile with the
  changes in custody counts (see the Day 3 reconciliation checks). This is
  kept as a stated limitation and is not investigated further.
- Because of this, in_hhs (measured directly) is the main measure of HHS
  load, and throughput above 1 is not read as evidence of backlog clearing.

## 2. KPI definitions
| KPI | Formula | Plain meaning |
|---|---|---|
| Transfer Efficiency Ratio | transferred ÷ children in CBP custody | Share of children in custody transferred out in a day. Can exceed 1 because custody is a point-in-time count. |
| Discharge Effectiveness Index | discharged ÷ children in HHS care | Share of children in HHS care discharged in a day. |
| Pipeline Throughput | discharged ÷ apprehended, over 7 reporting days | Children leaving per child entering. Unreliable when arrivals are very low. |
| Backlog Accumulation Rate | (HHS care on last day of month - first day) ÷ (reporting days - 1) | Children added to (+) or removed from (-) HHS care per reporting day. Sensitive to the first and last day. |
| Outcome Stability Score | std ÷ mean of daily discharges in a month | Consistency of discharges; lower is steadier. Inflated by within-month trends and by small counts. |

## 3. Monthly KPI results (monthly_kpis.csv)
- Backlog rate was positive in 20 of 36 months and negative in 16. Largest
  growth: Aug 2023 (+107/day), Jul 2023 (+95), Nov 2023 (+68), Sep 2023 (+55),
  Feb 2024 (+37), Dec 2023 (+36). Largest declines: Jan 2024 (-129), Jan 2025
  (-118), Oct 2023 (-73), May 2023 (-69), Mar 2024 (-67), Feb 2025 (-61).
  Jan 2023 (+177) covers only 8 reporting days.
- The growth months agree with the build-up periods found independently on
  Day 3 (Jul-Aug 2023, Nov-Dec 2023, Nov-Dec 2024), which supports both
  results.
- Stability score was 0.16-0.29 from Jan 2023 to Jan 2025, rose to 0.74 (Feb
  2025) and 0.88 (Mar 2025) when discharges fell within those months, and was
  0.32-0.55 from Apr 2025. Later values are not directly comparable because
  daily counts are much smaller.
- Share of reporting days with arrivals above discharges was 0-10% in every
  month of 2023, rose to 30-50% in several months of 2024, and ranged 0-50%
  in 2025. The gap between discharges and arrivals narrowed during 2024. No
  cause is claimed.

## 4. Day-of-week pattern (Sunday to Thursday only)
- Friday (2 rows) excluded; Saturday absent, so a weekend comparison is not
  possible. Results are given for two periods because volumes differ greatly
  (split at 1 March 2025, chosen from the monthly chart).

| Weekday | Before Mar 2025: avg discharged | Discharge effectiveness | From Mar 2025: avg discharged | Discharge effectiveness |
|---|---|---|---|---|
| Sunday | 288 | 0.039 | 8.4 | 0.004 |
| Monday | 211 | 0.028 | 11.5 | 0.005 |
| Tuesday | 183 | 0.024 | 12.6 | 0.006 |
| Wednesday | 221 | 0.029 | 13.9 | 0.006 |
| Thursday | 277 | 0.036 | 14.9 | 0.007 |

- Before Mar 2025 (about 520 reporting days): discharges were highest on
  Sunday and Thursday and lowest on Tuesday; Sunday was about 57% higher than
  Tuesday. Discharge effectiveness shows the same ranking.
- From Mar 2025 (about 200 reporting days): discharges averaged 8-15 per day,
  lowest on Sunday and highest on Thursday. With such small counts the
  weekday differences (about 6 children) are not reliable, and the earlier
  ranking does not continue.
- Whole-file weekday averages (Day 4) mostly reflect the earlier period and
  are not used as the main result.
- Transfers show almost no weekday pattern in the whole-file analysis
  (124-133 per day).
- Daily discharges vary widely within each weekday, so this is a tendency in
  the averages, not a rule for individual days. Causes cannot be determined
  from the data.
- Files: weekday_by_period.csv, figures/weekday_by_period.png

## 5. Data quality summary
| Check | Result |
|---|---|
| Raw rows | 1,170 (450 fully blank rows removed, 720 kept) |
| Date range | 12 Jan 2023 to 21 Dec 2025 (355 calendar days missing) |
| Weekday coverage | Sunday-Thursday; Saturday absent; Friday 2 rows (13 Sep 2024, 11 Apr 2025), excluded from the weekday comparison |
| Gaps of 5+ days | 6 (longest 10 days, at the start of the file) |
| Duplicates, negatives, missing values after cleaning | None |
| Text-to-number fix | "Children in HHS Care" column |
| Zero apprehensions | 2 days (15 Jul, 10 Aug 2025); throughput left blank, not set to 0 |
| Zero-flow days | 3 with zero transfers (17 Mar, 9 Jul, 16 Jul 2025), 1 with zero discharges (30 Nov 2025); kept as valid |
| Flows vs custody counts | Do not fully reconcile; data used as provided |

## 6. Assumptions and analytical choices
| Item | Choice |
|---|---|
| Rolling windows | 7 reporting days (not calendar days) |
| HHS build-up period | 15+ reporting days where care exceeded its level 7 reporting days earlier; major = rise of 20% or more |
| Sudden drop | 7-day average discharges at least 30% below the previous 7 days; episodes of 2+ rows shown |
| Slow-moving period | No 20-day window with a range over 10% of the mean; runs of 20+ rows, overlaps merged |
| Period split | 1 March 2025, chosen from the monthly chart |
| Weekday comparison | Sunday-Thursday only; Friday excluded; Saturday absent |
| Main measure of HHS load | in_hhs |
| Dashboard alert defaults | HHS growth 5%, throughput 1.0, discharge drop 30% (adjustable) |
| Monthly figures | Averages per reporting day, not monthly totals |

## 7. Progress
- Done: KPI definitions with monthly values, weekday pattern by period,
  data-quality and assumptions tables.
- Next: dashboard additions (monthly trends panel, pipeline flow diagram,
  About panel), recommendations, research paper, executive summary, README,
  deployment.  
  

  # Notes: alert evaluation, insights, recommendations and dashboard update

## 1. Early-warning alert evaluation (HHS care level)
Build-up periods are those from backlog_periods.csv (9 periods, 255 reporting
days in total). Each alert compares the care level with its value N reporting
days earlier.

| Tier | Rule | Alert days (of 720) | Inside build-up periods | Outside |
|---|---|---|---|---|
| 1 (watch) | at least 5% above 7 reporting days earlier | 97 | 66 (68%) | 31 (32%) |
| 2 (confirm) | at least 10% above 15 reporting days earlier | 81 | 64 (79%) | 17 (21%) |
| 3 (slow growth) | at least 10% above 30 reporting days earlier | 103 | 78 (76%) | 25 (24%) |

First alert in each build-up period:

| Period | Tier 1 | Tier 2 | Tier 3 |
|---|---|---|---|
| 4 Jul-31 Aug 2023 (major) | day 2 (98% of rise ahead) | 11 Jul | 24 Jul |
| 5-27 Sep 2023 | day 6 (42% ahead) | 5 Sep | 5 Sep |
| 6 Nov-21 Dec 2023 (major) | day 2 (91% ahead) | 28 Nov | 5 Dec |
| 20 Aug-12 Sep 2024 | day 5 (36% ahead) | 11 Sep | 11 Sep |
| 26 Nov-26 Dec 2024 | day 6 (58% ahead) | 12 Dec | 24 Dec |
| 20 Mar-28 Apr 2025 | none | none | none |
| 30 Apr-4 Jun 2025 | none | none | 27 May |
| 27 Aug-3 Nov 2025 | day 17 (48% ahead) | none | 5 Oct |
| 9 Nov-21 Dec 2025 | none | none | none |

- Tier 1 outside-period alert days formed 7 short clusters (1-9 reporting
  days, largest 7-day rise 5.6-18.8%), matching small, brief rises in care.
  The earliest (31 Jan-7 Feb 2023) compares across the 10-day data gap at the
  start of the file, so its 18.8% spans about 19 calendar days.
- Tier 2 is the most selective but slower. Tier 3 catches slow growth in two
  small 2025 periods but fires late (29 calendar days into Nov-Dec 2023 and
  within 2 days of the end of both 2024 periods).
- Limits: retrospective check on the data used to define the periods (a
  similar 7-day comparison), not an independent test. None of the tiers
  fires on more than about a third of the days inside the periods. Some
  outside alert days may follow a period's end or reflect small rises; not
  split further.
- Files: alert_lead_time.csv, alert_false_alarms.csv

## 2. Throughput window check
| Window | Median | Days above 5 | Maximum | Std |
|---|---|---|---|---|
| 7 reporting days | 1.68 | 36 | 13.8 | 1.59 |
| 30 reporting days | 1.65 | 1 | 5.1 | 0.87 |

The longer window removes most low-arrival spikes without moving the typical
value, but reacts more slowly. The windows cover slightly different days (the
30-day series starts 23 rows later).

## 3. Throughput spikes (explained)
- 17 Jul 2025 (13.8): 11 apprehended and 152 discharged in the window;
  apprehensions were 0-3 per day, so the spike reflects a very small
  denominator.
- 6-7 Feb 2023 (about 11.4): 150 apprehended and 1,724 discharged;
  discharges were moderately above the overall median (median 231.5 in
  Jan-Feb 2023 vs 181) and apprehensions were low relative to discharges
  (11-34 per day) before rising to 93-124 on 8-9 Feb.

## 4. Insights
| # | Insight | Evidence | Confidence |
|---|---|---|---|
| 1 | HHS care grew in large build-ups, mostly in 2023 | Jul-Aug 2023 +4,013 (+65.5%) over 40 reporting days; Nov-Dec 2023 +2,089 (+22.5%) over 32; peak about 11,400 in Dec 2023 | High |
| 2 | Each major build-up was followed by a fall | About 8,000 within weeks of the Dec 2023 peak; about 2,200 by Mar 2025 | High |
| 3 | Discharges and arrivals moved closer during 2024 | Discharges about 295/day (Jan 2024) to about 166 (Dec 2024); arrivals 95-158; days with arrivals above discharges 0-10% (2023) to 30-50% in several 2024 months | Medium |
| 4 | Arrivals and discharges fell sharply in early 2025 | Arrivals about 158/day (Dec 2024), 60, 16, then 3-12; discharges 151 (Jan), 61 (Feb), 14 (Mar), then 8-19; care settled at 2,000-2,500 | High for the pattern, none for the cause |
| 5 | Discharges differed by weekday before Mar 2025 | Sunday 288, Thursday 277, Tuesday 183; effectiveness 0.039, 0.036 vs 0.024 | Medium |
| 6 | Short-window throughput is unreliable at low arrivals | See section 2 | High |
| 7 | Discharge consistency was steady until early 2025 | Stability score 0.16-0.29 to Jan 2025, then 0.74-0.88 in Feb-Mar 2025 | Medium |

## 5. Recommendations
Limited to monitoring, investigation, reporting and data improvements. The
dataset describes what happened, not why, so none assumes a cause.
- R1. Monitor HHS care with a three-tier early warning (section 1).
- R2. Review whether discharge processing varies across the week, starting
  with Tuesday (before Mar 2025: Tuesday 183 vs Sunday 288 and Thursday 277;
  later daily counts of 8-15 are too small to show a reliable pattern).
- R3. Report throughput over 30 reporting days beside the 7-day value and
  absolute counts (section 2).
- R4. Use volume-aware indicators; show absolute counts beside ratios and
  review thresholds when the care level moves by 50% or more (discharge
  effectiveness fell from about 0.03 to about 0.005 as daily discharges fell
  from about 150 to 8-19).
- R5. Close the data gaps (no Saturday, 2 Friday rows, 6 gaps of 5+ days,
  daily totals only) so process speed and a weekday-versus-weekend comparison
  can be measured.

## 6. Dashboard update
- Alerts: three HHS care tiers (7, 15 and 30 reporting days) with adjustable
  thresholds; throughput alerts for 7 and 30 reporting days; discharge-drop
  alert. The alert table on the full range and default thresholds gives Tier
  1 = 97, Tier 2 = 81, Tier 3 = 103 flagged reporting days, matching the
  notebook analysis.
- New throughput chart (7 vs 30 reporting days) on the Bottlenecks tab.
- New "Insights & recommendations" tab with the insights table and the five
  recommendations (static; does not change with the date range).
- The dashboard now has five tabs: Overview, Bottlenecks, Efficiency, Monthly
  trends, Insights & recommendations.

## 7. Status
- Done: analysis, KPIs, alert evaluation, insights and recommendations,
  dashboard with all brief modules.
- Next: deploy the dashboard, research paper, executive summary, README (with
  live link and screenshot), final checks (Restart & Run All on every
  notebook, consistent numbers across paper, summary and dashboard).