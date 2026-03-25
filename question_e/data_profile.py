#!/usr/bin/env python3
"""
Stage 1 (DataProfile): profile CMS DFC facility data for downstream pipeline stages.
"""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path
from typing import Any

import pandas as pd


REQUIRED_MORTALITY_COLUMN = "Mortality Rate (Facility)"
REQUIRED_SMR_DATE_COLUMN = "SMR Date"


@dataclass(frozen=True)
class ParsedPeriod:
    period_start: date
    period_end: date

    @property
    def days_inclusive(self) -> int:
        return (self.period_end - self.period_start).days + 1


_SMR_PERIOD_PATTERN = re.compile(r"^(?P<start>\d{2}[A-Za-z]{3}\d{4})-(?P<end>\d{2}[A-Za-z]{3}\d{4})$")


def parse_smr_period(raw_value: str) -> ParsedPeriod | None:
    value = raw_value.strip()
    match = _SMR_PERIOD_PATTERN.match(value)
    if not match:
        return None
    start_raw = match.group("start")
    end_raw = match.group("end")
    try:
        period_start = datetime.strptime(start_raw, "%d%b%Y").date()
        period_end = datetime.strptime(end_raw, "%d%b%Y").date()
    except ValueError:
        return None
    return ParsedPeriod(period_start=period_start, period_end=period_end)


def summarize_numeric(values: pd.Series) -> dict[str, Any]:
    if values.empty:
        return {"count": 0, "min": None, "max": None, "mean": None, "median": None}
    return {
        "count": int(values.count()),
        "min": float(values.min()),
        "max": float(values.max()),
        "mean": float(values.mean()),
        "median": float(values.median()),
    }


def build_profile(csv_path: Path) -> dict[str, Any]:
    dataframe = pd.read_csv(csv_path, dtype=str, keep_default_na=False)

    missing_required = [
        column
        for column in (REQUIRED_MORTALITY_COLUMN, REQUIRED_SMR_DATE_COLUMN)
        if column not in dataframe.columns
    ]
    if missing_required:
        raise ValueError(
            f"Missing required columns: {missing_required}. "
            "DataProfile stage cannot proceed with this dataset."
        )

    mortality_raw = dataframe[REQUIRED_MORTALITY_COLUMN].astype(str).str.strip()
    mortality_numeric = pd.to_numeric(mortality_raw, errors="coerce")

    mortality_numeric_mask = mortality_numeric.notna()
    mortality_blank_mask = mortality_raw.eq("")
    mortality_non_numeric_mask = mortality_raw.ne("") & ~mortality_numeric_mask

    smr_raw = dataframe[REQUIRED_SMR_DATE_COLUMN].astype(str)
    parsed_periods: list[ParsedPeriod | None] = [parse_smr_period(value) for value in smr_raw]

    parse_success = [period for period in parsed_periods if period is not None]
    parse_failed_count = len(parsed_periods) - len(parse_success)

    period_lengths = [period.days_inclusive for period in parse_success]
    period_length_counter = Counter(period_lengths)

    month_like_periods = [
        period
        for period in parse_success
        if 28 <= period.days_inclusive <= 31 and period.period_start.day == 1
    ]
    monthly_granularity_available = len(month_like_periods) > 0

    unique_smr_values = Counter(smr_raw.str.strip())
    top_smr_values = [
        {"value": value, "count": count}
        for value, count in unique_smr_values.most_common(5)
    ]

    fallback_response: dict[str, Any] | None = None
    if not monthly_granularity_available:
        dominant_period = top_smr_values[0]["value"] if top_smr_values else None
        dominant_days = period_length_counter.most_common(1)[0][0] if period_length_counter else None
        fallback_response = {
            "status": "fallback_required",
            "reason": (
                "Monthly granularity is unavailable in source data. "
                "All parsable SMR periods are multi-day ranges beyond a single month."
            ),
            "fallback_granularity": "period",
            "period_column": REQUIRED_SMR_DATE_COLUMN,
            "period_mapping": {
                "period_start": "parsed from the first segment of 'SMR Date'",
                "period_end": "parsed from the second segment of 'SMR Date'",
            },
            "dominant_period_value": dominant_period,
            "dominant_period_length_days": dominant_days,
        }

    profile = {
        "dataset_path": str(csv_path),
        "row_count": int(len(dataframe)),
        "column_count": int(len(dataframe.columns)),
        "confirmed_columns": {
            "mortality": REQUIRED_MORTALITY_COLUMN,
            "mortality_time_period": REQUIRED_SMR_DATE_COLUMN,
        },
        "mortality_profile": {
            "numeric_rows": int(mortality_numeric_mask.sum()),
            "blank_rows": int(mortality_blank_mask.sum()),
            "non_numeric_rows": int(mortality_non_numeric_mask.sum()),
            "numeric_stats_excluding_non_numeric": summarize_numeric(
                mortality_numeric[mortality_numeric_mask]
            ),
            "non_numeric_values_top5": [
                {"value": value, "count": count}
                for value, count in Counter(mortality_raw[mortality_non_numeric_mask]).most_common(5)
            ],
        },
        "smr_date_profile": {
            "parse_success_rows": int(len(parse_success)),
            "parse_failed_rows": int(parse_failed_count),
            "top_values": top_smr_values,
            "period_length_days_top5": [
                {"days": days, "count": count}
                for days, count in period_length_counter.most_common(5)
            ],
            "monthly_granularity_available": monthly_granularity_available,
            "parsed_period_fields": {
                "period_start_field_name": "period_start",
                "period_end_field_name": "period_end",
            },
        },
        "documented_fallback_response": fallback_response,
    }
    return profile


def render_markdown(profile: dict[str, Any]) -> str:
    mortality = profile["mortality_profile"]
    smr_date = profile["smr_date_profile"]
    fallback = profile.get("documented_fallback_response")

    lines = [
        "# Stage 1 Data Profile",
        "",
        f"- Dataset: `{profile['dataset_path']}`",
        f"- Row count: {profile['row_count']}",
        f"- Column count: {profile['column_count']}",
        "",
        "## Confirmed Required Columns",
        "",
        f"- Mortality column: `{profile['confirmed_columns']['mortality']}`",
        f"- Time period column for mortality: `{profile['confirmed_columns']['mortality_time_period']}`",
        "",
        "## Mortality Profiling",
        "",
        f"- Numeric rows: {mortality['numeric_rows']}",
        f"- Blank rows: {mortality['blank_rows']}",
        f"- Non-numeric rows: {mortality['non_numeric_rows']}",
        "- Numeric stats (non-numeric excluded):",
        f"  - min: {mortality['numeric_stats_excluding_non_numeric']['min']}",
        f"  - max: {mortality['numeric_stats_excluding_non_numeric']['max']}",
        f"  - mean: {mortality['numeric_stats_excluding_non_numeric']['mean']}",
        f"  - median: {mortality['numeric_stats_excluding_non_numeric']['median']}",
        "",
        "## SMR Date Parsing",
        "",
        f"- Parse success rows: {smr_date['parse_success_rows']}",
        f"- Parse failed rows: {smr_date['parse_failed_rows']}",
        f"- Monthly granularity available: {smr_date['monthly_granularity_available']}",
        f"- Parsed fields: `period_start`, `period_end`",
        "",
    ]

    if fallback:
        lines.extend(
            [
                "## Fallback",
                "",
                f"- Status: `{fallback['status']}`",
                f"- Reason: {fallback['reason']}",
                f"- Fallback granularity: `{fallback['fallback_granularity']}`",
                f"- Dominant period value: `{fallback['dominant_period_value']}`",
                f"- Dominant period length (days): {fallback['dominant_period_length_days']}",
                "",
            ]
        )

    return "\n".join(lines)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Profile DFC_FACILITY CSV for question_e Stage 1.")
    parser.add_argument(
        "--csv",
        default="DFC_FACILITY.csv",
        help="Path to source CSV (default: DFC_FACILITY.csv in current working directory).",
    )
    parser.add_argument(
        "--out-json",
        default="data_profile_report.json",
        help="Output JSON report path.",
    )
    parser.add_argument(
        "--out-md",
        default="data_profile_report.md",
        help="Output markdown report path.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    csv_path = Path(args.csv).resolve()
    out_json_path = Path(args.out_json).resolve()
    out_md_path = Path(args.out_md).resolve()

    profile = build_profile(csv_path)

    out_json_path.write_text(json.dumps(profile, indent=2), encoding="utf-8")
    out_md_path.write_text(render_markdown(profile), encoding="utf-8")

    print(f"Wrote JSON report: {out_json_path}")
    print(f"Wrote markdown report: {out_md_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
