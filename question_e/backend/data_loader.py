from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pandas as pd

# Explicit source column mappings (no silent renames)
SOURCE_FACILITY = "Facility Name"
SOURCE_STATE = "State"
SOURCE_ZIP = "ZIP Code"
SOURCE_CITY = "City/Town"
SOURCE_MORTALITY = "Mortality Rate (Facility)"
SOURCE_PERIOD = "SMR Date"

CANONICAL_FIELDS = [
    "facilityName",
    "state",
    "zip",
    "city",
    "mortality",
    "period_start",
    "period_end",
    "year",
    "month",
]


@dataclass(frozen=True)
class DataLoaderResult:
    data: pd.DataFrame
    metadata: dict[str, Any]


def _require_columns(frame: pd.DataFrame, required: list[str]) -> None:
    missing = [column for column in required if column not in frame.columns]
    if missing:
        raise ValueError(f"Missing required source columns: {missing}")


def _clean_text_column(series: pd.Series) -> pd.Series:
    return series.astype(str).str.strip()


def _parse_smr_period(series: pd.Series) -> tuple[pd.Series, pd.Series]:
    extracted = _clean_text_column(series).str.extract(
        r"^(?P<period_start>\d{2}[A-Za-z]{3}\d{4})-(?P<period_end>\d{2}[A-Za-z]{3}\d{4})$"
    )
    period_start = pd.to_datetime(extracted["period_start"], format="%d%b%Y", errors="coerce")
    period_end = pd.to_datetime(extracted["period_end"], format="%d%b%Y", errors="coerce")
    return period_start, period_end


def load_facility_data(csv_path: str | Path) -> DataLoaderResult:
    source_path = Path(csv_path)
    source = pd.read_csv(source_path, dtype=str, keep_default_na=False)

    _require_columns(
        source,
        [
            SOURCE_FACILITY,
            SOURCE_STATE,
            SOURCE_ZIP,
            SOURCE_CITY,
            SOURCE_MORTALITY,
            SOURCE_PERIOD,
        ],
    )

    mortality_raw = _clean_text_column(source[SOURCE_MORTALITY])
    mortality = pd.to_numeric(mortality_raw, errors="coerce")
    blank_mortality_mask = mortality_raw.eq("")
    non_numeric_mortality_mask = mortality_raw.ne("") & mortality.isna()

    period_start, period_end = _parse_smr_period(source[SOURCE_PERIOD])
    year = period_start.dt.year.astype("Int64")
    month = period_start.dt.month.astype("Int64")

    period_days = (period_end - period_start).dt.days + 1
    monthly_granularity_mask = (
        period_start.notna()
        & period_end.notna()
        & period_days.between(28, 31, inclusive="both")
        & period_start.dt.day.eq(1)
        & period_end.dt.is_month_end
    )
    monthly_granularity_available = bool(monthly_granularity_mask.any())

    canonical = pd.DataFrame(
        {
            "facilityName": _clean_text_column(source[SOURCE_FACILITY]),
            "state": _clean_text_column(source[SOURCE_STATE]),
            "zip": _clean_text_column(source[SOURCE_ZIP]),
            "city": _clean_text_column(source[SOURCE_CITY]),
            "mortality": mortality,
            "period_start": period_start,
            "period_end": period_end,
            "year": year,
            "month": month,
        },
        columns=CANONICAL_FIELDS,
    )

    fallback_response: dict[str, Any] | None = None
    if not monthly_granularity_available:
        dominant_period = _clean_text_column(source[SOURCE_PERIOD]).value_counts()
        fallback_response = {
            "status": "fallback_required",
            "reason": (
                "Monthly granularity is unavailable from 'SMR Date'. "
                "Data should be treated as period-level."
            ),
            "period_field": SOURCE_PERIOD,
            "period_start_field": "period_start",
            "period_end_field": "period_end",
            "year_month_behavior": (
                "year and month are derived from period_start as a best-effort fallback."
            ),
            "dominant_period_value": dominant_period.index[0] if len(dominant_period) else None,
            "dominant_period_count": int(dominant_period.iloc[0]) if len(dominant_period) else 0,
        }

    parse_success_mask = period_start.notna() & period_end.notna()

    metadata: dict[str, Any] = {
        "source_path": str(source_path.resolve()),
        "row_count": int(len(canonical)),
        "canonical_fields": CANONICAL_FIELDS,
        "mappings": {
            "facilityName": SOURCE_FACILITY,
            "state": SOURCE_STATE,
            "zip": SOURCE_ZIP,
            "city": SOURCE_CITY,
            "mortality": SOURCE_MORTALITY,
            "period": SOURCE_PERIOD,
        },
        "mortality_quality": {
            "numeric_rows": int(mortality.notna().sum()),
            "blank_rows": int(blank_mortality_mask.sum()),
            "non_numeric_rows": int(non_numeric_mortality_mask.sum()),
        },
        "period_quality": {
            "parse_success_rows": int(parse_success_mask.sum()),
            "parse_failed_rows": int((~parse_success_mask).sum()),
            "monthly_granularity_available": monthly_granularity_available,
        },
        "fallback_response": fallback_response,
    }

    return DataLoaderResult(data=canonical, metadata=metadata)
