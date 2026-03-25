from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pandas as pd


@dataclass(frozen=True)
class FilterParams:
    year: int | None = None
    month: int | None = None
    state: str | None = None
    zip_code: str | None = None
    facility: str | None = None

    def as_dict(self) -> dict[str, Any]:
        return {
            "year": self.year,
            "month": self.month,
            "state": self.state,
            "zip": self.zip_code,
            "facility": self.facility,
        }


def _clean_optional_text(value: str | None) -> str | None:
    if value is None:
        return None
    cleaned = value.strip()
    return cleaned if cleaned else None


def normalize_filters(
    *,
    year: int | None,
    month: int | None,
    state: str | None,
    zip_code: str | None,
    facility: str | None,
) -> FilterParams:
    return FilterParams(
        year=year,
        month=month,
        state=_clean_optional_text(state),
        zip_code=_clean_optional_text(zip_code),
        facility=_clean_optional_text(facility),
    )


def apply_filters(frame: pd.DataFrame, params: FilterParams) -> pd.DataFrame:
    filtered = frame

    if params.year is not None:
        filtered = filtered.loc[filtered["year"] == params.year]

    if params.month is not None:
        filtered = filtered.loc[filtered["month"] == params.month]

    if params.state is not None:
        state_filter = params.state.casefold()
        filtered = filtered.loc[filtered["state"].str.casefold() == state_filter]

    if params.zip_code is not None:
        # ZIPs stay as strings to preserve leading zeroes and allow prefix filtering.
        filtered = filtered.loc[filtered["zip"].str.startswith(params.zip_code, na=False)]

    if params.facility is not None:
        filtered = filtered.loc[
            filtered["facilityName"].str.contains(params.facility, case=False, na=False)
        ]

    return filtered
