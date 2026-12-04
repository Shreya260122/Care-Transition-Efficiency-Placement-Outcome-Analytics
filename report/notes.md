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
