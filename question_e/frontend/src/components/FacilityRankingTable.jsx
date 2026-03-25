function formatMortality(value) {
  if (value === null || value === undefined) return "N/A";
  return value.toFixed(2);
}

function FacilityRankingTable({ rows }) {
  return (
    <section className="panel table-wrap">
      <h3>Facility Ranking (Highest Mortality First)</h3>
      {rows?.length ? (
        <table>
          <thead>
            <tr>
              <th>Rank</th>
              <th>Facility</th>
              <th>State</th>
              <th>ZIP</th>
              <th>City</th>
              <th>Mortality</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((row) => (
              <tr key={`${row.rank}-${row.facilityName}-${row.zip}`}>
                <td>{row.rank}</td>
                <td>{row.facilityName}</td>
                <td>{row.state}</td>
                <td>{row.zip}</td>
                <td>{row.city}</td>
                <td>{formatMortality(row.mortality)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      ) : (
        <div className="empty">No ranked facilities for current filter set.</div>
      )}
    </section>
  );
}

export default FacilityRankingTable;
