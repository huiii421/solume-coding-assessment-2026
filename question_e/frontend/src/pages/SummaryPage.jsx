import { useEffect, useMemo, useState } from "react";
import { getOptions, getSummary, getTable } from "../api";
import FilterBar from "../components/FilterBar";
import StatsCards from "../components/StatsCards";
import DataTable from "../components/DataTable";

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

function formatMortality(value) {
  return value === null || value === undefined ? "N/A" : value.toFixed(2);
}

function TopFacilitiesTable({ title, rows }) {
  return (
    <section className="panel table-wrap">
      <h3>{title}</h3>
      {rows.length === 0 ? (
        <div className="empty">No numeric mortality values for this filter set.</div>
      ) : (
        <table>
          <thead>
            <tr>
              <th>Facility</th>
              <th>State</th>
              <th>ZIP</th>
              <th>Mortality</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((row, index) => (
              <tr key={`${row.facilityName}-${row.zip}-${index}`}>
                <td>{row.facilityName}</td>
                <td>{row.state}</td>
                <td>{row.zip}</td>
                <td>{formatMortality(row.mortality)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </section>
  );
}

function SummaryPage() {
  const [options, setOptions] = useState({ years: [], months: [], states: [], fallback: null });
  const [filters, setFilters] = useState(EMPTY_FILTERS);
  const [appliedFilters, setAppliedFilters] = useState(EMPTY_FILTERS);
  const [summary, setSummary] = useState(null);
  const [tableData, setTableData] = useState({ data: [], total: 0, page: 1, pageSize: 20 });
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(20);
  const [loading, setLoading] = useState(false);
  const [tableLoading, setTableLoading] = useState(false);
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
        setError("Failed to load filter options. Check backend server.");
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

    getSummary(apiFilters)
      .then((response) => {
        if (!mounted) return;
        setSummary(response);
      })
      .catch(() => {
        if (!mounted) return;
        setError("Failed to load summary data.");
      })
      .finally(() => {
        if (!mounted) return;
        setLoading(false);
      });

    return () => {
      mounted = false;
    };
  }, [appliedFilters]);

  useEffect(() => {
    const apiFilters = toApiFilters(appliedFilters);
    let mounted = true;
    setTableLoading(true);
    getTable(apiFilters, page, pageSize)
      .then((response) => {
        if (!mounted) return;
        setTableData(response);
      })
      .catch(() => {
        if (!mounted) return;
        setError("Failed to load table data.");
      })
      .finally(() => {
        if (!mounted) return;
        setTableLoading(false);
      });
    return () => {
      mounted = false;
    };
  }, [appliedFilters, page, pageSize]);

  const fallbackMessage = useMemo(() => {
    const fallback = summary?.fallback?.fallbackResponse ?? options?.fallback?.fallbackResponse;
    if (!fallback) return "";
    return `${fallback.reason} (${fallback.year_month_behavior})`;
  }, [summary, options]);

  const onApplyFilters = () => {
    setAppliedFilters(filters);
    setPage(1);
  };

  const onResetFilters = () => {
    setFilters(EMPTY_FILTERS);
    setAppliedFilters(EMPTY_FILTERS);
    setPage(1);
    setPageSize(20);
  };

  return (
    <div>
      <FilterBar
        filters={filters}
        setFilters={setFilters}
        options={options}
        onApply={onApplyFilters}
        onReset={onResetFilters}
        loading={loading || tableLoading}
      />

      {fallbackMessage ? <p className="notice">{fallbackMessage}</p> : null}
      {error ? <p className="notice error">{error}</p> : null}

      <StatsCards summary={summary} />

      <div className="two-col">
        <TopFacilitiesTable title="Top 10 Highest Mortality" rows={summary?.top10Highest ?? []} />
        <TopFacilitiesTable title="Top 10 Lowest Mortality" rows={summary?.top10Lowest ?? []} />
      </div>

      <DataTable
        title={tableLoading ? "Facilities (loading...)" : "Facilities"}
        rows={tableData.data}
        page={page}
        pageSize={pageSize}
        total={tableData.total}
        onPageChange={setPage}
        onPageSizeChange={(size) => {
          setPageSize(size);
          setPage(1);
        }}
      />
    </div>
  );
}

export default SummaryPage;
