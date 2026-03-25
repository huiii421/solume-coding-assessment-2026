# Question E - CMS Dialysis Facility Mortality Dashboard

Full-stack application for filtering, summarizing, and analyzing `Mortality Rate (Facility)` from CMS dialysis facility data.

## Scope and Data Rules

- Source dataset: `question_e/DFC_FACILITY.csv`
- Confirmed source columns (kept exactly as-is, no silent renames):
  - Mortality: `Mortality Rate (Facility)`
  - Time period: `SMR Date`
- `SMR Date` is parsed into:
  - `period_start`
  - `period_end`
- Non-numeric mortality values are excluded from numeric stats (avg/min/max/top/buckets).
- Monthly granularity is unavailable in this dataset, so month/year are derived from `period_start` as documented fallback behavior.

## Project Structure

```text
question_e/
  backend/
    __init__.py
    main.py
    data_loader.py
    filters.py
    aggregations.py
    requirements.txt
    tests/test_api.py
  frontend/
    src/
      App.jsx
      api.js
      pages/SummaryPage.jsx
      pages/AnalysisPage.jsx
      components/
      components/charts/
    package.json
  DFC_FACILITY.csv
  README.md
  qa_report.md
```

## Prerequisites

- Python 3.11+ (tested with Python 3.13)
- Node.js 18+ (tested with Node.js 22)

## Backend Setup and Run

From `question_e`:

```bash
python -m pip install -r backend/requirements.txt
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Optional dataset override:

```bash
# PowerShell
$env:QUESTION_E_DATASET="D:\path\to\your\DFC_FACILITY.csv"
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

### Backend Test Command

```bash
python -m pytest backend/tests -q
```

## Manual API Discovery and Checks

After backend startup, use these methods to manually find and verify APIs.

### 1) API docs (recommended)

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`
- OpenAPI JSON: `http://127.0.0.1:8000/openapi.json`

Notes:

- `http://127.0.0.1:8000/` returns `404` by design (no homepage route).
- `http://127.0.0.1:8000/api/` returns `404` by design (only specific `/api/*` routes exist).

### 2) Browser quick checks

Open these URLs directly:

- `http://127.0.0.1:8000/health`
- `http://127.0.0.1:8000/api/options`
- `http://127.0.0.1:8000/api/summary`
- `http://127.0.0.1:8000/api/table?page=1&pageSize=10`
- `http://127.0.0.1:8000/api/analysis`

### 3) Command-line checks

Git Bash / Linux / macOS:

```bash
curl "http://127.0.0.1:8000/health"
curl "http://127.0.0.1:8000/api/summary?state=CA"
curl "http://127.0.0.1:8000/api/table?page=2&pageSize=10&state=CA"
curl "http://127.0.0.1:8000/api/analysis?state=TX"
```

PowerShell:

```powershell
Invoke-RestMethod "http://127.0.0.1:8000/health"
Invoke-RestMethod "http://127.0.0.1:8000/api/summary?state=CA"
Invoke-RestMethod "http://127.0.0.1:8000/api/table?page=2&pageSize=10&state=CA"
Invoke-RestMethod "http://127.0.0.1:8000/api/analysis?state=TX"
```

## Frontend Setup and Run

From `question_e/frontend`:

```bash
npm install
npm run dev
```

- Frontend dev URL: `http://localhost:5173`
- Backend API base URL is configured in `frontend/src/api.js` as `http://localhost:8000`

Production build:

```bash
npm run build
```

## API Endpoints

Base URL: `http://127.0.0.1:8000`

### 1) `GET /api/options`

Returns filter options and fallback context.

Example:

```bash
curl "http://127.0.0.1:8000/api/options"
```

### 2) `GET /api/summary`

Filters: `year`, `month`, `state`, `zip`, `facility`

Example:

```bash
curl "http://127.0.0.1:8000/api/summary?state=CA"
```

### 3) `GET /api/table`

Filters + pagination: `page`, `pageSize`

Example:

```bash
curl "http://127.0.0.1:8000/api/table?state=CA&page=2&pageSize=10"
```

### 4) `GET /api/analysis`

Returns chart aggregates and ranking.

Example:

```bash
curl "http://127.0.0.1:8000/api/analysis?state=TX"
```

### 5) `GET /health`

Simple health and dataset metadata check.

## Filter and Behavior Notes

- `facility` filter is case-insensitive substring match.
- `zip` filter is string-prefix matching and preserves leading zeros.
- `page` is 1-based; invalid values fail validation.
- If `month` filter is used while monthly granularity is unavailable, API returns explicit fallback warning and applies derived month behavior from `period_start`.

## Frontend Integration Notes

- Summary page (`/`) calls:
  - `GET /api/options`
  - `GET /api/summary`
  - `GET /api/table`
- Analysis page (`/analysis`) calls:
  - `GET /api/options`
  - `GET /api/analysis`

## Known Limitations

- Source `SMR Date` is a multi-year period (`01Jan2021-31Dec2024`) for all rows in this dataset, so true monthly trend is not available.
- Frontend production build currently has a large JS bundle warning (Recharts-heavy build, ~599 kB minified main chunk).
- No dedicated frontend unit/E2E test suite yet (integration validated via backend/API checks + build).

## QA Evidence

See `question_e/qa_report.md` for executed commands and key outputs.
