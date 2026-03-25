# Stage 1 Data Profile

- Dataset: `D:\jobs\codingtest\question_e\DFC_FACILITY.csv`
- Row count: 7557
- Column count: 142

## Confirmed Required Columns

- Mortality column: `Mortality Rate (Facility)`
- Time period column for mortality: `SMR Date`

## Mortality Profiling

- Numeric rows: 7273
- Blank rows: 284
- Non-numeric rows: 0
- Numeric stats (non-numeric excluded):
  - min: 0.0
  - max: 66.4
  - mean: 21.796658875292174
  - median: 21.3

## SMR Date Parsing

- Parse success rows: 7557
- Parse failed rows: 0
- Monthly granularity available: False
- Parsed fields: `period_start`, `period_end`

## Fallback

- Status: `fallback_required`
- Reason: Monthly granularity is unavailable in source data. All parsable SMR periods are multi-day ranges beyond a single month.
- Fallback granularity: `period`
- Dominant period value: `01Jan2021-31Dec2024`
- Dominant period length (days): 1461
