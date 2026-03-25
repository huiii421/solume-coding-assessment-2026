import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis
} from "recharts";

function MonthlyTrendChart({ data }) {
  if (!data?.length) {
    return <div className="empty">No monthly trend data available.</div>;
  }

  return (
    <ResponsiveContainer width="100%" height={260}>
      <LineChart data={data}>
        <CartesianGrid strokeDasharray="3 3" />
        <XAxis dataKey="month" />
        <YAxis />
        <Tooltip />
        <Line type="monotone" dataKey="avgMortality" stroke="#007a78" strokeWidth={2} />
      </LineChart>
    </ResponsiveContainer>
  );
}

export default MonthlyTrendChart;
