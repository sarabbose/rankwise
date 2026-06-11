import React, { useEffect, useState } from "react";
import {
  ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid, Cell,
} from "recharts";
import { api } from "../api";

const METRIC_DEFS = [
  { key: "ndcg@10", label: "NDCG@10", desc: "Graded ranking quality, top 10" },
  { key: "map", label: "MAP", desc: "Mean average precision" },
  { key: "mrr", label: "MRR", desc: "Mean reciprocal rank" },
  { key: "precision@5", label: "Precision@5", desc: "Relevant in top 5" },
  { key: "precision@10", label: "Precision@10", desc: "Relevant in top 10" },
];

export default function Ranking() {
  const [metrics, setMetrics] = useState({});
  const [features, setFeatures] = useState([]);

  useEffect(() => {
    api.metrics().then(setMetrics).catch(() => {});
    api.importance().then((d) => setFeatures(d.features || [])).catch(() => {});
  }, []);

  return (
    <div className="space-y-8">
      <header>
        <h1 className="font-display text-3xl font-bold text-ink">Ranking Insights</h1>
        <p className="text-muted mt-1">
          Evaluation metrics and learned feature importance for the ranking model.
        </p>
      </header>

      <div className="grid grid-cols-2 lg:grid-cols-5 gap-4">
        {METRIC_DEFS.map((m) => (
          <div key={m.key} className="card p-5">
            <div className="font-display text-3xl font-bold text-ink">
              {metrics[m.key]?.toFixed ? metrics[m.key].toFixed(3) : "—"}
            </div>
            <div className="text-sm font-medium text-ink mt-1">{m.label}</div>
            <div className="text-xs text-muted mt-0.5">{m.desc}</div>
          </div>
        ))}
      </div>

      <div className="card p-6">
        <div className="flex items-center justify-between mb-4">
          <h2 className="font-display text-lg font-bold text-ink">
            XGBoost Feature Importance
          </h2>
          <span className="text-xs text-muted">
            model: {metrics.model || "—"} · {metrics.test_queries || 0} test queries
          </span>
        </div>
        <div style={{ width: "100%", height: 380 }}>
          <ResponsiveContainer>
            <BarChart data={features} layout="vertical"
                      margin={{ left: 40, right: 16 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#E5E7EB" horizontal={false} />
              <XAxis type="number" tick={{ fontSize: 11, fill: "#6B7280" }} />
              <YAxis type="category" dataKey="feature" width={110}
                     tick={{ fontSize: 11, fill: "#111827" }} />
              <Tooltip />
              <Bar dataKey="importance" radius={[0, 4, 4, 0]}>
                {features.map((_, i) => (
                  <Cell key={i} fill={i === 0 ? "#2563EB" : "#60A5FA"} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
}
