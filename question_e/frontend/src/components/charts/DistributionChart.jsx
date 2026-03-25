import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis
} from "recharts";

function DistributionChart({ data }) {
  if (!data?.length) {
    return <div className="empty">No distribution data available.</div>;
  }

  return (
    <ResponsiveContainer width="100%" height={260}>
      <BarChart data={data}>
        <CartesianGrid strokeDasharray="3 3" />
        <XAxis dataKey="bucket" />
        <YAxis />
        <Tooltip />
        <Bar dataKey="count" fill="#d96d1f" />
      </BarChart>
    </ResponsiveContainer>
  );
}

export default DistributionChart;
