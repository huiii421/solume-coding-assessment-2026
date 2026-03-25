# Solume Coding Assessment - Unified README (English)

This repository contains my submission for three assessment sections from the coding review.

## 1. Repository Structure

```text
codingtest/
  seesionA/      # Section A: Data Analysis (Question A/B/C)
  sessionB/      # Section B: Algorithm (Question D)
  question_e/    # Section C: Full-Stack (Question E)
```

Notes:

- The folder name `seesionA` is kept as-is from my local workspace.
- Each task is placed in a separate folder, matching the submission instruction.

## 2. Environment

Recommended versions:

- Python 3.11+ (validated with Python 3.13)
- Node.js 18+ (validated with Node.js 22 for `question_e/frontend`)

## 3. Task Summary

### 3.1 Section A - Data Analysis (Question A/B/C)

Directory: `seesionA/`

Main deliverables:

- Dataset: `bmw_global_sales_2018_2025.csv`
- Notebooks:
  - `questionA_bmw_bev_analysis.ipynb`
  - `questionB_price_elasticity_report.ipynb`
  - `questionC_bmw_seasonal_analysis.ipynb`
- Figures: `fig*.png`, `Qc_fig*.png`
- Output file: `bmw_seasonal_analysis_results.xlsx`

How to review:

```bash
cd seesionA
jupyter lab
```

Open the three notebooks in order to review methodology, charts, and conclusions.

---

### 3.2 Section B - Algorithm (Question D)

Directory: `sessionB/`

Main deliverables:

- Solution: `solution.py`
- Random stress test: `test_random.py`
- Explanation report: `REPORT_EN.md`

Run solution:

```bash
cd sessionB
python solution.py < input.txt > output.txt
```

Run stress test:

```bash
cd sessionB
python test_random.py
```

Optional stress test parameters:

```bash
python test_random.py --max-n 11 --cases-per-n 200 --seed 42
```

---

### 3.3 Section C - Full-Stack (Question E)

Directory: `question_e/`

Main deliverables:

- Backend (FastAPI): `question_e/backend/`
- Frontend (React + Vite): `question_e/frontend/`
- Dataset: `question_e/DFC_FACILITY.csv`
- Detailed docs: `question_e/README.md`
- QA evidence: `question_e/qa_report.md`

Backend setup and run:

```bash
cd question_e
python -m pip install -r backend/requirements.txt
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Frontend setup and run (new terminal):

```bash
cd question_e/frontend
npm install
npm run dev
```

URLs:

- Frontend: `http://localhost:5173`
- Backend Swagger docs: `http://127.0.0.1:8000/docs`

## 4. Quick Validation Checklist

### Section A

- The three notebooks open and contain full analysis and visual outputs.

### Section B

- `solution.py` accepts standard input and prints expected output format.
- `test_random.py` can run and pass under reasonable parameters.

### Section C

- Backend APIs are available:
  - `/health`
  - `/api/options`
  - `/api/summary`
  - `/api/table`
  - `/api/analysis`
- Frontend pages are available:
  - `/` (Summary page)
  - `/analysis` (Analysis page)

## 5. Notes for Reviewer

- This repository focuses on source code, reproducibility, and correctness checks.
- Generated/local dependency folders are intentionally excluded from version control (for example: `node_modules`, `dist`, `.venv`, `__pycache__`).
- For Question E API behavior and edge-case validation details, please see:
  - `question_e/README.md`
  - `question_e/qa_report.md`
