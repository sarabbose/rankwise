import React, { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { Package, SearchCheck, ListChecks, Gauge } from "lucide-react";
import {
  ResponsiveContainer, AreaChart, Area, XAxis, YAxis, Tooltip, CartesianGrid,
} from "recharts";
import { api } from "../api";

const CARDS = [
  { key: "products_indexed", label: "Products Indexed", icon: Package },
  { key: "searches_logged", label: "Searches Logged", icon: SearchCheck },
  { key: "queries_processed", label: "Queries Processed", icon: ListChecks },
  { key: "avg_relevance_score", label: "Avg Relevance Score", icon: Gauge },
];

export default function Dashboard() {
  const [stats, setStats] = useState({});
  const [trend, setTrend] = useState([]);

  useEffect(() => {
    api.stats().then(setStats).catch(() => {});
    api.analytics().then((a) => setTrend(a.trend || [])).catch(() => {});
  }, []);

  return (
    <div className="space-y-8">
      <header>
        <h1 className="font-display text-3xl font-bold text-ink">Dashboard</h1>
        <p className="text-muted mt-1">Live overview of the RankWise search platform.</p>
      </header>

      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {CARDS.map((c, i) => {
          const Icon = c.icon;
          return (
            <motion.div
              key={c.key}
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.06 }}
              className="card p-5"
            >
              <span className="grid place-items-center w-9 h-9 rounded-lg bg-blue-50 text-accent mb-3">
                <Icon size={18} />
              </span>
              <div className="font-display text-3xl font-bold text-ink">
                {stats[c.key] ?? "—"}
              </div>
              <div className="text-sm text-muted mt-1">{c.label}</div>
            </motion.div>
          );
        })}
      </div>

      <div className="card p-6">
        <h2 className="font-display text-lg font-bold text-ink mb-4">Search Volume</h2>
        <div style={{ width: "100%", height: 280 }}>
          <ResponsiveContainer>
            <AreaChart data={trend} margin={{ left: -16, right: 8, top: 8 }}>
              <defs>
                <linearGradient id="v" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="#2563EB" stopOpacity={0.3} />
                  <stop offset="100%" stopColor="#2563EB" stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#E5E7EB" vertical={false} />
              <XAxis dataKey="day" tick={{ fontSize: 11, fill: "#6B7280" }} />
              <YAxis tick={{ fontSize: 11, fill: "#6B7280" }} allowDecimals={false} />
              <Tooltip />
              <Area type="monotone" dataKey="searches" stroke="#2563EB"
                    strokeWidth={2} fill="url(#v)" />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
}
