from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from typing import Any

from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware

from backend.aggregations import build_analysis, build_filter_options, build_summary, build_table
from backend.data_loader import DataLoaderResult, load_facility_data
from backend.filters import FilterParams, apply_filters, normalize_filters

DEFAULT_DATASET_PATH = Path(__file__).resolve().parent.parent / "DFC_FACILITY.csv"

app = FastAPI(title="Question E - CMS Dialysis Mortality API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _dataset_path() -> Path:
    configured = os.getenv("QUESTION_E_DATASET")
    return Path(configured) if configured else DEFAULT_DATASET_PATH


@lru_cache(maxsize=1)
def get_loader_result() -> DataLoaderResult:
    return load_facility_data(_dataset_path())


def _fallback_context(loader: DataLoaderResult, params: FilterParams) -> dict[str, Any]:
    fallback = loader.metadata.get("fallback_response")
    monthly_available = bool(
        loader.metadata.get("period_quality", {}).get("monthly_granularity_available", False)
    )
    month_filter_mode = (
        "exact_month_from_period_start"
        if monthly_available
        else "best_effort_month_from_period_start"
    )
    context: dict[str, Any] = {
        "monthlyGranularityAvailable": monthly_available,
        "monthFilterMode": month_filter_mode,
        "fallbackResponse": fallback,
    }
    if params.month is not None and not monthly_available:
        context["monthFilterWarning"] = (
            "Month filter was applied using derived period_start month because the source "
            "SMR periods are not monthly."
        )
    return context


def _filters_from_query(
    *,
    year: int | None,
    month: int | None,
    state: str | None,
    zip_code: str | None,
    facility: str | None,
) -> FilterParams:
    return normalize_filters(
        year=year,
        month=month,
        state=state,
        zip_code=zip_code,
        facility=facility,
    )


@app.get("/health")
def health() -> dict[str, Any]:
    loader = get_loader_result()
    return {
        "status": "ok",
        "rowCount": loader.metadata["row_count"],
        "datasetPath": loader.metadata["source_path"],
    }


@app.get("/api/options")
def options() -> dict[str, Any]:
    loader = get_loader_result()
    return {
        **build_filter_options(loader.data),
        "fallback": _fallback_context(loader, FilterParams()),
    }


@app.get("/api/summary")
def summary(
    year: int | None = Query(default=None, ge=1900, le=2100),
    month: int | None = Query(default=None, ge=1, le=12),
    state: str | None = Query(default=None),
    zip_code: str | None = Query(default=None, alias="zip"),
    facility: str | None = Query(default=None),
) -> dict[str, Any]:
    loader = get_loader_result()
    filters = _filters_from_query(
        year=year,
        month=month,
        state=state,
        zip_code=zip_code,
        facility=facility,
    )
    filtered = apply_filters(loader.data, filters)

    return {
        **build_summary(filtered),
        "filtersApplied": filters.as_dict(),
        "fallback": _fallback_context(loader, filters),
    }


@app.get("/api/table")
def table(
    year: int | None = Query(default=None, ge=1900, le=2100),
    month: int | None = Query(default=None, ge=1, le=12),
    state: str | None = Query(default=None),
    zip_code: str | None = Query(default=None, alias="zip"),
    facility: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=200, alias="pageSize"),
) -> dict[str, Any]:
    loader = get_loader_result()
    filters = _filters_from_query(
        year=year,
        month=month,
        state=state,
        zip_code=zip_code,
        facility=facility,
    )
    filtered = apply_filters(loader.data, filters)

    return {
        **build_table(filtered, page=page, page_size=page_size),
        "filtersApplied": filters.as_dict(),
        "fallback": _fallback_context(loader, filters),
    }


@app.get("/api/analysis")
def analysis(
    year: int | None = Query(default=None, ge=1900, le=2100),
    month: int | None = Query(default=None, ge=1, le=12),
    state: str | None = Query(default=None),
    zip_code: str | None = Query(default=None, alias="zip"),
    facility: str | None = Query(default=None),
) -> dict[str, Any]:
    loader = get_loader_result()
    filters = _filters_from_query(
        year=year,
        month=month,
        state=state,
        zip_code=zip_code,
        facility=facility,
    )
    filtered = apply_filters(loader.data, filters)

    return {
        **build_analysis(filtered),
        "filtersApplied": filters.as_dict(),
        "fallback": _fallback_context(loader, filters),
    }

