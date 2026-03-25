# QA Report - Question E Integration

Date: 2026-03-26  
Scope owner: Worker D (QA + README Integration)

## 1) Backend Endpoint Checks (live server)

Command used (Python harness starts `uvicorn`, runs HTTP calls to `127.0.0.1:8000`, then stops server):

```bash
python - <<'PY'
# Starts backend.main:app and checks:
# /api/summary, /api/table?page=2&pageSize=10&state=CA, /api/analysis?state=TX, /api/summary?month=2
PY
```

Key outputs:

- `summary.total= 7557`
- `summary.numericMortalityCount= 7273`
- `summary.avgMortality= 21.8`
- `summary.fallback.monthlyGranularityAvailable= False`
- `table.page= 2 pageSize= 10 total= 738 rowsReturned= 10`
- `table.filtersApplied.state= CA`
- `analysis.monthlyTrend.count= 1`
- `analysis.byState.count= 1`
- `analysis.byZip.count= 15`
- `monthFallback.total= 0`
- `monthFallback.warning= Month filter was applied using derived period_start month because the source SMR periods are not monthly.`

Result: Pass

## 2) Edge Cases

### 2.1 Blank + Non-numeric mortality exclusion

Command used (temporary CSV with 3 rows: one numeric, one blank, one non-numeric):

```bash
python - <<'PY'
# Sets QUESTION_E_DATASET to temp CSV and checks /api/summary + /api/table
PY
```

Key outputs:

- `summary.total= 3`
- `summary.numericMortalityCount= 1`
- `summary.avgMortality= 25.5`
- `summary.minMortality= 25.5`
- `summary.maxMortality= 25.5`

Interpretation: blank and non-numeric mortality values are excluded from numeric metrics without crashing.

Result: Pass

### 2.2 Monthly granularity unavailable fallback

Observed from live endpoint output:

- `summary.fallback.monthlyGranularityAvailable= False`
- Month-filter response includes explicit warning and uses derived month behavior.

Result: Pass

## 3) Pagination and Filter Behavior

Command used:

```bash
python - <<'PY'
# TestClient checks:
# - page 1 vs page 2 row separation
# - facility case-insensitive substring filter
# - zip behavior in temp-dataset test
PY
```

Key outputs:

- `pagination.rows.p1= 5 pagination.rows.p2= 5`
- `pagination.same_first_row= False`
- `facility.query= chil facility.total= 53`
- Sample matches include:
  - `CHILDRENS HOSPITAL DIALYSIS`
  - `032314 PHOENIX CHILDRENS HOSPITAL- DI`
  - `ARKANSAS CHILDRENS HOSPITAL-DIALYSIS`
- From temp dataset: `table.zipValues= ['01234', '01235', '73301']` (leading zeros preserved)

Result: Pass

## 4) Frontend Integration Verification

### 4.1 API call wiring check

Command:

```bash
rg "<Route path=|SummaryPage|AnalysisPage|getSummary\\(|getTable\\(|getAnalysis\\(" frontend/src -n
```

Key outputs:

- Routes:
  - `frontend/src/App.jsx: <Route path="/" element={<SummaryPage />} />`
  - `frontend/src/App.jsx: <Route path="/analysis" element={<AnalysisPage />} />`
- Summary page calls:
  - `getSummary(apiFilters)`
  - `getTable(apiFilters, page, pageSize)`
- Analysis page calls:
  - `getAnalysis(apiFilters)`

Result: Pass

### 4.2 Frontend build validation

Command:

```bash
cd frontend
npm run build
```

Key output:

- `✓ built in 3.02s`
- Warning: large chunk size (`~599.46 kB`) after minification.

Result: Pass (with optimization note)

## 5) Remaining Risks

- Monthly analysis remains period-derived because source data has no month-level granularity.
- Frontend JS bundle size warning indicates a performance optimization opportunity (code-splitting/manual chunks).
- Frontend has no dedicated automated unit/E2E tests yet.
