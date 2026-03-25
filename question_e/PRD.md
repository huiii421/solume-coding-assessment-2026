# PRD — Question E: CMS Dialysis Facility Mortality Analysis
**Full-Stack Web Application**
Deadline: 27 March 2026, 09:00 AEDT

---

## 1. Overview

Build a small full-stack web application that lets users **filter, compare, and analyze
Mortality Rate (Facility)** across US dialysis facilities using CMS public data.

### Tech Stack (chosen for speed + correctness)
| Layer | Choice | Reason |
|---|---|---|
| Backend | Python + FastAPI | Fast to write, already used in project |
| Data storage | In-memory (CSV loaded at startup) | No DB setup needed, dataset is manageable |
| Frontend | React (Vite) + Recharts | Clean charts, fast scaffold |
| Styling | Tailwind CSS | Utility-first, no design time needed |

---

## 2. Data You Need to Download

### Step 1 — Go to:
```
https://data.cms.gov/provider-data/dataset/23ew-n7w9
```
This is the **"Dialysis Facility"** dataset on the CMS Provider Data Catalog.

### Step 2 — Download CSV
Click **"Download"** → **CSV**. The file is usually named something like
`dialysis_facility_compare.csv` or `DFC_FACILITY.csv`.

### Step 3 — Key columns you will use
| Column Name | Used For |
|---|---|
| `Facility Name` | Search/display |
| `State` | Filter + by-state analysis |
| `ZIP Code` | Filter + by-ZIP analysis |
| `Mortality Rate (Facility)` | Core metric — all analysis |
| `Measure Start Date` or `Period` | Extract year + month |
| `CMS Certification Number (CCN)` | Unique ID per facility |
| `City` | Display context |

> **Note**: Column names may differ slightly. Open the CSV first and check. The
> "Mortality Rate (Facility)" column may contain string values like "Better than
> expected", "As expected", "Worse than expected", OR numeric percentages.
> **You need the numeric version** — look for columns named
> `Standardized Mortality Ratio (SMR)` or similar numeric mortality columns.
> Confirm which column is numeric before building the backend.

### Where to also look if that URL doesn't work:
- https://data.cms.gov/provider-data/topics/dialysis-facilities
- Search "dialysis" on https://data.cms.gov/provider-data/

---

## 3. Architecture

```
question_e/
├── backend/
│   ├── main.py           # FastAPI app entry point
│   ├── data_loader.py    # CSV parsing + cleaning
│   ├── filters.py        # Filtering logic
│   ├── aggregations.py   # Summary + analysis computations
│   └── data/
│       └── dialysis.csv  # <-- Place your downloaded CSV here
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── pages/
│   │   │   ├── SummaryPage.jsx
│   │   │   └── AnalysisPage.jsx
│   │   ├── components/
│   │   │   ├── FilterBar.jsx
│   │   │   ├── StatsCards.jsx
│   │   │   ├── DataTable.jsx
│   │   │   └── charts/
│   │   │       ├── MonthlyTrendChart.jsx
│   │   │       ├── ByStateChart.jsx
│   │   │       ├── ByZipChart.jsx
│   │   │       └── DistributionChart.jsx
│   │   └── api.js        # Axios calls to backend
│   ├── index.html
│   ├── vite.config.js
│   └── package.json
└── README.md
```

---

## 4. Backend API Specification

### Base URL: `http://localhost:8000`

### Common Filter Query Params (all optional)
```
?year=2022&month=6&state=CA&zip=90210&facility=fresenius
```

---

### Endpoint 1: `GET /api/summary`
Returns aggregate stats for the filtered dataset.

```json
{
  "total": 7800,
  "avgMortality": 14.32,
  "minMortality": 6.1,
  "maxMortality": 28.5,
  "top10Highest": [
    { "facilityName": "...", "state": "TX", "zip": "75001", "mortality": 28.5 },
    ...
  ],
  "top10Lowest": [ ... ]
}
```

Edge cases:
- `mortality` = null / empty string / non-numeric → skip from stats, do NOT crash
- Return `null` for avg/min/max if no valid data after filtering

---

### Endpoint 2: `GET /api/table`
Paginated full data table.

Query params: filters + `?page=1&pageSize=20`

```json
{
  "data": [
    {
      "facilityName": "...",
      "state": "CA",
      "zip": "90210",
      "city": "...",
      "mortality": 14.2,
      "year": 2022,
      "month": 6
    }
  ],
  "page": 1,
  "pageSize": 20,
  "total": 7800
}
```

---

### Endpoint 3: `GET /api/analysis`
Aggregated data for charts.

```json
{
  "monthlyTrend": [
    { "month": 1, "avgMortality": 13.4 },
    { "month": 2, "avgMortality": 14.1 },
    ...
  ],
  "byState": [
    { "state": "CA", "avgMortality": 13.2, "count": 450 },
    ...
  ],
  "byZip": [
    { "zip": "90210", "avgMortality": 12.1, "count": 3 },
    ...
  ],
  "distribution": [
    { "bucket": "0-5",  "count": 120 },
    { "bucket": "5-10", "count": 890 },
    { "bucket": "10-15","count": 3200 },
    { "bucket": "15-20","count": 2100 },
    { "bucket": "20+",  "count": 340 }
  ]
}
```

---

## 5. Frontend Page Specification

### Page 1: Summary (`/`)

**Filter Bar** (top of page, horizontal):
- Year → `<select>` (options from data)
- Month → `<select>` (1–12, labeled Jan–Dec)
- State → `<select>` (options from data)
- ZIP Code → `<input type="text">`
- Facility Name → `<input type="text" placeholder="Search...">`
- `[Apply Filters]` button

**Stats Cards Row** (4 cards):
- Total Facilities
- Avg Mortality Rate
- Max Mortality Rate
- Min Mortality Rate

**Two side-by-side tables**:
- Top 10 Highest Mortality Facilities
- Top 10 Lowest Mortality Facilities

**Full Data Table** (paginated):
- Columns: Facility Name, State, ZIP, City, Mortality Rate, Year, Month
- Pagination controls: prev/next, page numbers, page size selector (10/20/50)

---

### Page 2: Analysis (`/analysis`)

**Same Filter Bar** (reuse FilterBar component)

**Charts** (2 per row):
1. **Monthly Trend** — Line chart: x=Month, y=Avg Mortality Rate
2. **By State** — Horizontal bar chart: top 20 states by avg mortality
3. **By ZIP** — Bar chart: top 15 ZIPs by avg mortality (only if not too many)
4. **Distribution** — Bar/histogram chart: count per mortality bucket

**Facility Ranking Table**:
- All facilities sorted by mortality desc, with rank column

---

## 6. Epics & Agent Breakdown

### Epic 1 — Data Layer + Backend Core
**Assigned Agent: Agent 1 (Backend)**
Tasks:
- [ ] Scaffold FastAPI project (`uvicorn`, `pandas`, `fastapi`, `python-multipart`)
- [ ] `data_loader.py`: load CSV, infer/parse date columns, extract year/month, cast mortality to float, drop invalid
- [ ] `filters.py`: apply query param filters to DataFrame
- [ ] `aggregations.py`: compute summary stats, top10, monthly trend, by-state, by-zip, distribution buckets
- [ ] `main.py`: wire up 3 endpoints + CORS headers (allow `localhost:5173`)
- [ ] Basic error handling: 400 for bad params, 200 with empty arrays if no data

**Deliverable**: `uvicorn main:app` runs, all 3 endpoints return correct JSON

---

### Epic 2 — Frontend: Summary Page
**Assigned Agent: Agent 2 (Frontend - Summary)**
Tasks:
- [ ] Scaffold Vite + React project, install `axios`, `recharts`, `tailwindcss`
- [ ] `api.js`: functions `getSummary(filters)`, `getTable(filters, page, pageSize)`, `getAnalysis(filters)`
- [ ] `FilterBar.jsx`: controlled inputs for year/month/state/zip/facility, emits `onApply(filters)`
- [ ] `StatsCards.jsx`: 4 stat cards from `/api/summary`
- [ ] Top10 tables (highest + lowest) using summary response
- [ ] `DataTable.jsx`: paginated table from `/api/table`, with client-side pagination UI
- [ ] `SummaryPage.jsx`: compose all above, manage filter state

**Deliverable**: Page 1 fully functional, filters work, table paginates

---

### Epic 3 — Frontend: Analysis Page
**Assigned Agent: Agent 3 (Frontend - Analysis)**
Tasks:
- [ ] `MonthlyTrendChart.jsx`: Recharts LineChart from `analysis.monthlyTrend`
- [ ] `ByStateChart.jsx`: Recharts BarChart (horizontal) from `analysis.byState`
- [ ] `ByZipChart.jsx`: Recharts BarChart from `analysis.byZip`
- [ ] `DistributionChart.jsx`: Recharts BarChart from `analysis.distribution`
- [ ] Facility ranking table (sorted by mortality)
- [ ] `AnalysisPage.jsx`: compose charts + table, reuse FilterBar
- [ ] `App.jsx`: routing between `/` and `/analysis` with nav header

**Deliverable**: Page 2 fully functional with 4 charts

---

### Epic 4 — Integration + README
**Assigned Agent: Agent 1 (Backend)** (or merge task)
Tasks:
- [ ] Test all endpoints with real CSV data, verify numbers are correct
- [ ] Handle edge: all mortality values null → return `null` not crash
- [ ] Handle edge: zip filter with leading zeros (e.g. "01234")
- [ ] Facility name search: case-insensitive substring match
- [ ] `README.md`: setup instructions (install Python deps, install npm deps, run both servers)

---

## 7. Agent Execution Plan

```
┌─────────────────────────────────────────────────────────┐
│  You provide: dialysis.csv in backend/data/             │
└────────────────────────┬────────────────────────────────┘
                         │
              ┌──────────▼──────────┐
              │  Agent 1 (Backend)  │  Epic 1 + 4
              │  FastAPI + data     │
              └──────────┬──────────┘
                         │ (API ready, endpoints confirmed)
              ┌──────────┴───────────────────┐
              │                              │
   ┌──────────▼──────────┐      ┌───────────▼───────────┐
   │  Agent 2 (Summary)  │      │  Agent 3 (Analysis)   │
   │  Page 1 Frontend    │      │  Page 2 Frontend       │
   └──────────┬──────────┘      └───────────┬───────────┘
              │                              │
              └──────────────┬───────────────┘
                             │
                    Final integration test
```

**Run order**:
1. Download CSV → place in `backend/data/dialysis.csv`
2. Run Agent 1 → backend working
3. Run Agent 2 + Agent 3 in **parallel** (both depend on API contract above, not each other)
4. Final smoke test

---

## 8. Data You Need To Get (Action Items)

Before any agent runs, you need:

| # | Action | URL |
|---|---|---|
| 1 | Download dialysis facility CSV | https://data.cms.gov/provider-data/dataset/23ew-n7w9 |
| 2 | Check which column is numeric mortality | Open CSV in Excel/Notepad |
| 3 | Note exact column names | Especially: date column, mortality column, state, zip |
| 4 | Place CSV at `question_e/backend/data/dialysis.csv` | — |

After downloading, tell me:
- The **exact column name** for mortality (numeric)
- The **exact column name** for the date/period field
- The **approximate row count**

Then I can finalize `data_loader.py` with the correct column names.

---

## 9. Bonus Items (implement if time allows)
- CSV export of filtered table (`GET /api/export?...` → returns CSV file)
- National average line on ByState chart
- Outlier highlight in table (red if mortality > national avg + 2 stddev)
