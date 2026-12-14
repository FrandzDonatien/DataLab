
"use client";

import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";

const data = [
  { run: "Run 1", rate: 25 },
  { run: "Run 2", rate: 40 },
  { run: "Run 3", rate: 50 },
  { run: "Run 4", rate: 60 },
  { run: "Run 5", rate: 50 },
  { run: "Run 6", rate: 75 },
  { run: "Run 7", rate: 75 },
  { run: "Run 8", rate: 75 },
];

export default function AnomalyTrend() {
  return (
    <div className="chart-card">
      <div className="chart-header">
        <div>
          <h3>Anomaly rate evolution</h3>
          <p>Historical control performance</p>
        </div>
        <span className="chart-period">Last 8 runs</span>
      </div>

      <ResponsiveContainer width="100%" height={290}>
        <LineChart
          data={data}
          margin={{ top: 20, right: 15, left: -15, bottom: 5 }}
        >
          <CartesianGrid
            stroke="#263449"
            strokeDasharray="3 3"
            vertical={false}
          />

          <XAxis
            dataKey="run"
            stroke="#8391a7"
            tick={{ fontSize: 10 }}
            axisLine={false}
            tickLine={false}
          />

          <YAxis
            domain={[0, 100]}
            stroke="#8391a7"
            tick={{ fontSize: 10 }}
            tickFormatter={(value) => `${value}%`}
            axisLine={false}
            tickLine={false}
          />

          <Tooltip
            formatter={(value) => [`${value}%`, "Anomaly rate"]}
            contentStyle={{
              background: "#111b2b",
              border: "1px solid #293a52",
              borderRadius: "8px",
              color: "#fff",
            }}
          />

          <Line
            type="monotone"
            dataKey="rate"
            stroke="#3985ff"
            strokeWidth={3}
            dot={{ fill: "#3985ff", r: 4 }}
            activeDot={{ r: 7 }}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
