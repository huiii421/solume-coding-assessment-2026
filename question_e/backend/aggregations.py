from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd


def _with_numeric_mortality(frame: pd.DataFrame) -> pd.DataFrame:
    normalized = frame.copy()
    normalized["mortality"] = pd.to_numeric(normalized["mortality"], errors="coerce")
    return normalized


def _round_or_none(value: float | None) -> float | None:
    if value is None or pd.isna(value):
        return None
    return round(float(value), 2)


def _date_to_iso(value: Any) -> str | None:
    if value is None or pd.isna(value):
        return None
    if isinstance(value, pd.Timestamp):
        return value.date().isoformat()
    return str(value)


def _nullable_int(value: Any) -> int | None:
    if value is None or pd.isna(value):
        return None
    return int(value)


def _row_to_facility_record(row: pd.Series) -> dict[str, Any]:
    mortality_value = pd.to_numeric(pd.Series([row["mortality"]]), errors="coerce").iloc[0]
    return {
        "facilityName": row["facilityName"],
        "state": row["state"],
        "zip": row["zip"],
        "city": row["city"],
        "mortality": None if pd.isna(mortality_value) else round(float(mortality_value), 2),
        "periodStart": _date_to_iso(row["period_start"]),
        "periodEnd": _date_to_iso(row["period_end"]),
        "year": _nullable_int(row["year"]),
        "month": _nullable_int(row["month"]),
    }


def build_summary(frame: pd.DataFrame) -> dict[str, Any]:
    normalized = _with_numeric_mortality(frame)
    numeric = normalized.loc[normalized["mortality"].notna()].copy()

    top_highest = numeric.nlargest(10, "mortality")
    top_lowest = numeric.nsmallest(10, "mortality")

    return {
        "total": int(len(frame)),
        "numericMortalityCount": int(len(numeric)),
        "avgMortality": _round_or_none(numeric["mortality"].mean() if len(numeric) else None),
        "minMortality": _round_or_none(numeric["mortality"].min() if len(numeric) else None),
        "maxMortality": _round_or_none(numeric["mortality"].max() if len(numeric) else None),
        "top10Highest": [_row_to_facility_record(row) for _, row in top_highest.iterrows()],
        "top10Lowest": [_row_to_facility_record(row) for _, row in top_lowest.iterrows()],
    }


def build_table(frame: pd.DataFrame, *, page: int, page_size: int) -> dict[str, Any]:
    total = int(len(frame))
    start = (page - 1) * page_size
    end = start + page_size

    paged = frame.iloc[start:end]
    data = [_row_to_facility_record(row) for _, row in paged.iterrows()]

    return {
        "data": data,
        "page": page,
        "pageSize": page_size,
        "total": total,
    }


def _group_avg_count(
    frame: pd.DataFrame, *, field: str, limit: int | None = None
) -> list[dict[str, Any]]:
    normalized = _with_numeric_mortality(frame)
    numeric = normalized.loc[normalized["mortality"].notna()]
    grouped = (
        numeric.groupby(field, dropna=True)["mortality"]
        .agg(avgMortality="mean", count="size")
        .reset_index()
        .sort_values(by=["avgMortality", "count"], ascending=[False, False])
    )
    if limit is not None:
        grouped = grouped.head(limit)

    results = []
    for _, row in grouped.iterrows():
        results.append(
            {
                field: row[field],
                "avgMortality": _round_or_none(row["avgMortality"]),
                "count": int(row["count"]),
            }
        )
    return results


def _build_distribution(frame: pd.DataFrame) -> list[dict[str, Any]]:
    normalized = _with_numeric_mortality(frame)
    numeric = normalized.loc[normalized["mortality"].notna(), "mortality"]
    if numeric.empty:
        return [
            {"bucket": "0-5", "count": 0},
            {"bucket": "5-10", "count": 0},
            {"bucket": "10-15", "count": 0},
            {"bucket": "15-20", "count": 0},
            {"bucket": "20+", "count": 0},
        ]

    bins = [0, 5, 10, 15, 20, np.inf]
    labels = ["0-5", "5-10", "10-15", "15-20", "20+"]

    buckets = pd.cut(
        numeric,
        bins=bins,
        labels=labels,
        right=False,
        include_lowest=True,
    )

    counts = buckets.value_counts(sort=False)
    return [{"bucket": label, "count": int(counts.get(label, 0))} for label in labels]


def _build_monthly_trend(frame: pd.DataFrame) -> list[dict[str, Any]]:
    normalized = _with_numeric_mortality(frame)
    numeric = normalized.loc[normalized["mortality"].notna()]
    if numeric.empty:
        return []

    grouped = (
        numeric.groupby("month", dropna=True)["mortality"]
        .agg(avgMortality="mean", count="size")
        .reset_index()
        .sort_values("month")
    )
    trend: list[dict[str, Any]] = []
    for _, row in grouped.iterrows():
        month_value = row["month"]
        if pd.isna(month_value):
            continue
        trend.append(
            {
                "month": int(month_value),
                "avgMortality": _round_or_none(row["avgMortality"]),
                "count": int(row["count"]),
            }
        )
    return trend


def _build_facility_ranking(frame: pd.DataFrame, *, limit: int = 200) -> list[dict[str, Any]]:
    normalized = _with_numeric_mortality(frame)
    numeric = normalized.loc[normalized["mortality"].notna()].copy()
    if numeric.empty:
        return []

    ranked = (
        numeric.sort_values(
            by=["mortality", "facilityName"],
            ascending=[False, True],
            kind="mergesort",
        )
        .head(limit)
        .reset_index(drop=True)
    )
    ranking: list[dict[str, Any]] = []
    for index, row in ranked.iterrows():
        record = _row_to_facility_record(row)
        record["rank"] = index + 1
        ranking.append(record)
    return ranking


def build_analysis(frame: pd.DataFrame) -> dict[str, Any]:
    return {
        "monthlyTrend": _build_monthly_trend(frame),
        "byState": _group_avg_count(frame, field="state", limit=20),
        "byZip": _group_avg_count(frame, field="zip", limit=15),
        "distribution": _build_distribution(frame),
        "facilityRanking": _build_facility_ranking(frame, limit=300),
    }


def build_filter_options(frame: pd.DataFrame) -> dict[str, Any]:
    years = sorted({int(value) for value in frame["year"].dropna().unique().tolist()})
    months = sorted({int(value) for value in frame["month"].dropna().unique().tolist()})
    states = sorted({value for value in frame["state"].dropna().unique().tolist() if value})

    return {
        "years": years,
        "months": months,
        "states": states,
    }
