import React, { useEffect, useState } from "react";
import {
  ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid,
} from "recharts";
import { api } from "../api";

function Stat({ label, value }) {
  return (
    <div className="card p-5">
      <div className="font-display text-3xl font-bold text-ink">{value}</div>
      <div className="text-sm text-muted mt-1">{label}</div>
    </div>
  );
}

export default function Analytics() {
  const [a, setA] = useState(null);

  useEffect(() => {
    api.analytics().then(setA).catch(() => {});
  }, []);

  if (!a) return <p className="text-muted">Loading analytics…</p>;

  return (
    <div className="space-y-8">
      <header>
        <h1 className="font-display text-3xl font-bold text-ink">Search Analytics</h1>
        <p className="text-muted mt-1">Query trends and search success across the platform.</p>
      </header>

      <div className="grid grid-cols-3 gap-4">
        <Stat label="Search Volume" value={a.search_volume} />
        <Stat label="Success Rate" value={`${a.success_rate}%`} />
        <Stat label="Avg Relevance" value={a.avg_relevance} />
      </div>

      <div className="card p-6">
        <h2 className="font-display text-lg font-bold text-ink mb-4">Most Searched Queries</h2>
        <div style={{ width: "100%", height: 340 }}>
          <ResponsiveContainer>
            <BarChart data={a.popular_queries} layout="vertical"
                      margin={{ left: 50, right: 16 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#E5E7EB" horizontal={false} />
              <XAxis type="number" tick={{ fontSize: 11, fill: "#6B7280" }}
                     allowDecimals={false} />
              <YAxis type="category" dataKey="query" width={130}
                     tick={{ fontSize: 11, fill: "#111827" }} />
              <Tooltip />
              <Bar dataKey="frequency" fill="#2563EB" radius={[0, 4, 4, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="card p-6">
        <h2 className="font-display text-lg font-bold text-ink mb-4">Query Frequency</h2>
        <table className="w-full text-sm">
          <thead>
            <tr className="text-left text-muted border-b border-line">
              <th className="py-2 font-medium">Query</th>
              <th className="py-2 font-medium text-right">Searches</th>
            </tr>
          </thead>
          <tbody>
            {a.popular_queries.map((q) => (
              <tr key={q.query} className="border-b border-line last:border-0">
                <td className="py-2 text-ink">{q.query}</td>
                <td className="py-2 text-right font-mono text-ink">{q.frequency}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
