const MONTHS = [
  { value: 1, label: "Jan" },
  { value: 2, label: "Feb" },
  { value: 3, label: "Mar" },
  { value: 4, label: "Apr" },
  { value: 5, label: "May" },
  { value: 6, label: "Jun" },
  { value: 7, label: "Jul" },
  { value: 8, label: "Aug" },
  { value: 9, label: "Sep" },
  { value: 10, label: "Oct" },
  { value: 11, label: "Nov" },
  { value: 12, label: "Dec" }
];

function FilterBar({
  filters,
  setFilters,
  options,
  onApply,
  onReset,
  loading = false
}) {
  return (
    <section className="panel filter-bar">
      <div className="filter-field">
        <label htmlFor="year-filter">Year</label>
        <select
          id="year-filter"
          value={filters.year}
          onChange={(event) => setFilters((prev) => ({ ...prev, year: event.target.value }))}
        >
          <option value="">All</option>
          {(options?.years ?? []).map((year) => (
            <option key={year} value={String(year)}>
              {year}
            </option>
          ))}
        </select>
      </div>

      <div className="filter-field">
        <label htmlFor="month-filter">Month</label>
        <select
          id="month-filter"
          value={filters.month}
          onChange={(event) => setFilters((prev) => ({ ...prev, month: event.target.value }))}
        >
          <option value="">All</option>
          {MONTHS.map((month) => (
            <option key={month.value} value={String(month.value)}>
              {month.label}
            </option>
          ))}
        </select>
      </div>

      <div className="filter-field">
        <label htmlFor="state-filter">State</label>
        <select
          id="state-filter"
          value={filters.state}
          onChange={(event) => setFilters((prev) => ({ ...prev, state: event.target.value }))}
        >
          <option value="">All</option>
          {(options?.states ?? []).map((state) => (
            <option key={state} value={state}>
              {state}
            </option>
          ))}
        </select>
      </div>

      <div className="filter-field">
        <label htmlFor="zip-filter">ZIP</label>
        <input
          id="zip-filter"
          type="text"
          value={filters.zip}
          placeholder="e.g. 01234"
          onChange={(event) => setFilters((prev) => ({ ...prev, zip: event.target.value }))}
        />
      </div>

      <div className="filter-field">
        <label htmlFor="facility-filter">Facility Name</label>
        <input
          id="facility-filter"
          type="text"
          value={filters.facility}
          placeholder="Search..."
          onChange={(event) => setFilters((prev) => ({ ...prev, facility: event.target.value }))}
        />
      </div>

      <div className="filter-actions">
        <button type="button" className="btn btn-primary" onClick={onApply} disabled={loading}>
          Apply Filters
        </button>
        <button type="button" className="btn btn-secondary" onClick={onReset} disabled={loading}>
          Reset
        </button>
      </div>
    </section>
  );
}

export default FilterBar;
