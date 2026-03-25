import { useEffect, useMemo, useState } from "react";
import { getAnalysis, getOptions } from "../api";
import FilterBar from "../components/FilterBar";
import MonthlyTrendChart from "../components/charts/MonthlyTrendChart";
import ByStateChart from "../components/charts/ByStateChart";
import ByZipChart from "../components/charts/ByZipChart";
import DistributionChart from "../components/charts/DistributionChart";
import FacilityRankingTable from "../components/FacilityRankingTable";

const EMPTY_FILTERS = {
  year: "",
  month: "",
  state: "",
  zip: "",
  facility: ""
};

function toApiFilters(filters) {
  return {
    year: filters.year ? Number(filters.year) : undefined,
    month: filters.month ? Number(filters.month) : undefined,
    state: filters.state || undefined,
    zip: filters.zip?.trim() || undefined,
    facility: filters.facility?.trim() || undefined
  };
}

function AnalysisPage() {
  const [options, setOptions] = useState({ years: [], months: [], states: [], fallback: null });
  const [filters, setFilters] = useState(EMPTY_FILTERS);
  const [appliedFilters, setAppliedFilters] = useState(EMPTY_FILTERS);
  const [analysis, setAnalysis] = useState({
    monthlyTrend: [],
    byState: [],
    byZip: [],
    distribution: [],
    facilityRanking: [],
    fallback: null
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    let mounted = true;
    getOptions()
      .then((response) => {
        if (!mounted) return;
        setOptions(response);
      })
      .catch(() => {
        if (!mounted) return;
        setError("Failed to load filter options.");
      });
    return () => {
      mounted = false;
    };
  }, []);

  useEffect(() => {
    const apiFilters = toApiFilters(appliedFilters);
    let mounted = true;
    setLoading(true);
    setError("");
    getAnalysis(apiFilters)
      .then((response) => {
        if (!mounted) return;
        setAnalysis(response);
      })
      .catch(() => {
        if (!mounted) return;
        setError("Failed to load analysis data.");
      })
      .finally(() => {
        if (!mounted) return;
        setLoading(false);
      });
    return () => {
      mounted = false;
    };
  }, [appliedFilters]);

  const fallbackMessage = useMemo(() => {
    const fallback = analysis?.fallback?.fallbackResponse ?? options?.fallback?.fallbackResponse;
    if (!fallback) return "";
    return `${fallback.reason} (${fallback.year_month_behavior})`;
  }, [analysis, options]);

  return (
    <div>
      <FilterBar
        filters={filters}
        setFilters={setFilters}
        options={options}
        onApply={() => setAppliedFilters(filters)}
        onReset={() => {
          setFilters(EMPTY_FILTERS);
          setAppliedFilters(EMPTY_FILTERS);
        }}
        loading={loading}
      />

      {fallbackMessage ? <p className="notice">{fallbackMessage}</p> : null}
      {error ? <p className="notice error">{error}</p> : null}

      <section className="charts-grid">
        <article className="panel chart-card">
          <h3>Monthly Trend</h3>
          <MonthlyTrendChart data={analysis.monthlyTrend} />
        </article>
        <article className="panel chart-card">
          <h3>By State (Top 20)</h3>
          <ByStateChart data={analysis.byState} />
        </article>
        <article className="panel chart-card">
          <h3>By ZIP (Top 15)</h3>
          <ByZipChart data={analysis.byZip} />
        </article>
        <article className="panel chart-card">
          <h3>Distribution</h3>
          <DistributionChart data={analysis.distribution} />
        </article>
      </section>

      <div style={{ marginTop: "16px" }}>
        <FacilityRankingTable rows={analysis.facilityRanking ?? []} />
      </div>
    </div>
  );
}

export default AnalysisPage;
