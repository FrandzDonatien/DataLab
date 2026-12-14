
"use client";

import {
  PieChart,
  Pie,
  Cell,
  ResponsiveContainer,
  Tooltip,
} from "recharts";

const data = [
  { name: "CRITICAL", value: 2, color: "#f05265" },
  { name: "HIGH", value: 0, color: "#f59e0b" },
  { name: "MEDIUM", value: 0, color: "#a78bfa" },
  { name: "LOW", value: 1, color: "#3985ff" },
];

export default function AnomalyChart() {
  return (
    <div className="chart-card">
      <div className="chart-header">
        <div>
          <h3>Anomaly distribution</h3>
          <p>Breakdown by severity level</p>
        </div>
        <span className="chart-period">Latest run</span>
      </div>

      <div className="donut-container">
        <ResponsiveContainer width="100%" height={240}>
          <PieChart>
            <Pie
              data={data.filter((item) => item.value > 0)}
              dataKey="value"
              nameKey="name"
              innerRadius={67}
              outerRadius={94}
              paddingAngle={4}
              stroke="none"
            >
              {data
                .filter((item) => item.value > 0)
                .map((item) => (
                  <Cell key={item.name} fill={item.color} />
                ))}
            </Pie>

            <Tooltip
              contentStyle={{
                background: "#111b2b",
                border: "1px solid #293a52",
                borderRadius: "8px",
                color: "#fff",
              }}
            />
          </PieChart>
        </ResponsiveContainer>

        <div className="donut-center">
          <strong>3</strong>
          <span>Anomalies</span>
        </div>
      </div>

      <div className="severity-legend">
        {data.map((item) => (
          <div key={item.name} className="legend-item">
            <span
              className="legend-dot"
              style={{ background: item.color }}
            />
            <span>{item.name}</span>
            <strong>{item.value}</strong>
          </div>
        ))}
      </div>
    </div>
  );
}
