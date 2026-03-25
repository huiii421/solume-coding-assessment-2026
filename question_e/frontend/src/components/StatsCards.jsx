function formatNumber(value) {
  if (value === null || value === undefined) return "N/A";
  return new Intl.NumberFormat("en-US", { maximumFractionDigits: 2 }).format(value);
}

function StatsCards({ summary }) {
  const cards = [
    { label: "Total Facilities", value: summary?.total ?? 0 },
    { label: "Avg Mortality Rate", value: summary?.avgMortality },
    { label: "Max Mortality Rate", value: summary?.maxMortality },
    { label: "Min Mortality Rate", value: summary?.minMortality }
  ];

  return (
    <section className="stats-grid">
      {cards.map((card) => (
        <article key={card.label} className="panel stat-card">
          <p className="stat-label">{card.label}</p>
          <p className="stat-value">{formatNumber(card.value)}</p>
        </article>
      ))}
    </section>
  );
}

export default StatsCards;
