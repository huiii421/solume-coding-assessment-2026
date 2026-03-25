from __future__ import annotations

import pandas as pd
from fastapi.testclient import TestClient

from backend.aggregations import build_summary
from backend.main import app, get_loader_result


client = TestClient(app)


def test_summary_returns_expected_shape() -> None:
    response = client.get("/api/summary")
    assert response.status_code == 200
    payload = response.json()

    assert payload["total"] == 7557
    assert payload["numericMortalityCount"] == 7273
    assert payload["avgMortality"] is not None
    assert len(payload["top10Highest"]) <= 10
    assert len(payload["top10Lowest"]) <= 10
    assert payload["fallback"]["monthlyGranularityAvailable"] is False
    assert payload["fallback"]["fallbackResponse"]["status"] == "fallback_required"


def test_table_zip_preserves_leading_zero() -> None:
    loader = get_loader_result()
    with_zero = loader.data.loc[loader.data["zip"].str.match(r"^0", na=False)]
    if with_zero.empty:
        return

    zip_value = with_zero.iloc[0]["zip"]
    response = client.get("/api/table", params={"zip": zip_value, "pageSize": 5})
    assert response.status_code == 200
    payload = response.json()
    assert payload["total"] > 0
    assert all(str(row["zip"]).startswith(zip_value) for row in payload["data"])


def test_facility_search_is_case_insensitive_substring() -> None:
    loader = get_loader_result()
    sample_name = loader.data.iloc[0]["facilityName"]
    query = sample_name[:4].lower()

    response = client.get("/api/table", params={"facility": query, "pageSize": 20})
    assert response.status_code == 200
    payload = response.json()
    assert payload["total"] > 0
    assert all(query in row["facilityName"].lower() for row in payload["data"])


def test_invalid_page_returns_validation_error() -> None:
    response = client.get("/api/table", params={"page": 0})
    assert response.status_code == 422


def test_month_filter_uses_fallback_warning() -> None:
    response = client.get("/api/summary", params={"month": 2})
    assert response.status_code == 200
    payload = response.json()
    assert payload["total"] == 0
    assert "monthFilterWarning" in payload["fallback"]


def test_summary_all_null_mortality_returns_null_stats() -> None:
    frame = pd.DataFrame(
        {
            "facilityName": ["A", "B"],
            "state": ["CA", "TX"],
            "zip": ["90001", "73301"],
            "city": ["Los Angeles", "Austin"],
            "mortality": [pd.NA, pd.NA],
            "period_start": [pd.NaT, pd.NaT],
            "period_end": [pd.NaT, pd.NaT],
            "year": [pd.NA, pd.NA],
            "month": [pd.NA, pd.NA],
        }
    )
    summary = build_summary(frame)
    assert summary["avgMortality"] is None
    assert summary["minMortality"] is None
    assert summary["maxMortality"] is None
    assert summary["numericMortalityCount"] == 0

