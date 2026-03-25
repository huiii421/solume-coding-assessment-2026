import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis
} from "recharts";

function ByStateChart({ data }) {
  if (!data?.length) {
    return <div className="empty">No state-level mortality data available.</div>;
  }

  return (
    <ResponsiveContainer width="100%" height={260}>
      <BarChart data={data} layout="vertical" margin={{ left: 20 }}>
        <CartesianGrid strokeDasharray="3 3" />
        <XAxis type="number" />
        <YAxis type="category" dataKey="state" width={60} />
        <Tooltip />
        <Bar dataKey="avgMortality" fill="#005a66" />
      </BarChart>
    </ResponsiveContainer>
  );
}

export default ByStateChart;
