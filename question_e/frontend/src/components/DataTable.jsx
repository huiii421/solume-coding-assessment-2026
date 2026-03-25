function formatMortality(value) {
  if (value === null || value === undefined) return "N/A";
  return value.toFixed(2);
}

function buildPageNumbers(page, totalPages) {
  const pages = [];
  const start = Math.max(1, page - 2);
  const end = Math.min(totalPages, page + 2);
  for (let cursor = start; cursor <= end; cursor += 1) {
    pages.push(cursor);
  }
  return pages;
}

function DataTable({
  title = "Facilities",
  rows,
  page,
  pageSize,
  total,
  onPageChange,
  onPageSizeChange
}) {
  const totalPages = Math.max(1, Math.ceil(total / pageSize));
  const visiblePages = buildPageNumbers(page, totalPages);

  return (
    <section className="panel table-wrap">
      <h3>{title}</h3>

      {rows.length === 0 ? (
        <div className="empty">No records match the selected filters.</div>
      ) : (
        <table>
          <thead>
            <tr>
              <th>Facility Name</th>
              <th>State</th>
              <th>ZIP</th>
              <th>City</th>
              <th>Mortality</th>
              <th>Year</th>
              <th>Month</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((row, index) => (
              <tr key={`${row.facilityName}-${row.zip}-${index}`}>
                <td>{row.facilityName}</td>
                <td>{row.state}</td>
                <td>{row.zip}</td>
                <td>{row.city}</td>
                <td>{formatMortality(row.mortality)}</td>
                <td>{row.year ?? "N/A"}</td>
                <td>{row.month ?? "N/A"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}

      <div className="data-table-controls">
        <div>
          Showing {rows.length} of {total} rows
        </div>

        <div>
          <label htmlFor="page-size-select">Page size: </label>
          <select
            id="page-size-select"
            value={String(pageSize)}
            onChange={(event) => onPageSizeChange(Number(event.target.value))}
          >
            {[10, 20, 50].map((size) => (
              <option key={size} value={String(size)}>
                {size}
              </option>
            ))}
          </select>
        </div>

        <div className="pager">
          <button type="button" onClick={() => onPageChange(page - 1)} disabled={page <= 1}>
            Prev
          </button>
          {visiblePages.map((pageNumber) => (
            <button
              type="button"
              key={pageNumber}
              className={page === pageNumber ? "active" : ""}
              onClick={() => onPageChange(pageNumber)}
            >
              {pageNumber}
            </button>
          ))}
          <button
            type="button"
            onClick={() => onPageChange(page + 1)}
            disabled={page >= totalPages}
          >
            Next
          </button>
        </div>
      </div>
    </section>
  );
}

export default DataTable;
