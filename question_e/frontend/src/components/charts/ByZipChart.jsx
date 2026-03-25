import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis
} from "recharts";

function ByZipChart({ data }) {
  if (!data?.length) {
    return <div className="empty">No ZIP-level mortality data available.</div>;
  }

  return (
    <ResponsiveContainer width="100%" height={260}>
      <BarChart data={data}>
        <CartesianGrid strokeDasharray="3 3" />
        <XAxis dataKey="zip" hide />
        <YAxis />
        <Tooltip />
        <Bar dataKey="avgMortality" fill="#0e948f" />
      </BarChart>
    </ResponsiveContainer>
  );
}

export default ByZipChart;
