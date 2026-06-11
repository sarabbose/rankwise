import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { motion } from "framer-motion";
import { Search, Layers, SlidersHorizontal, Cpu, ListOrdered, ArrowDown } from "lucide-react";
import { api } from "../api";

const STAGES = [
  { icon: Search, label: "Search Query", note: '"wireless headphones"' },
  { icon: Layers, label: "Candidate Retrieval", note: "TF-IDF · cosine · top 50" },
  { icon: SlidersHorizontal, label: "Feature Engineering", note: "11 ranking features" },
  { icon: Cpu, label: "XGBoost Ranking", note: "rank:ndcg objective" },
  { icon: ListOrdered, label: "Ranked Results", note: "sorted by relevance" },
];

function Pipeline() {
  return (
    <div className="card p-6 w-full">
      <p className="text-xs font-medium text-muted mb-4 uppercase tracking-wide">
        Ranking Pipeline
      </p>
      <div className="flex flex-col gap-2">
        {STAGES.map((s, i) => {
          const Icon = s.icon;
          return (
            <React.Fragment key={s.label}>
              <motion.div
                initial={{ opacity: 0, x: -16 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: i * 0.25, duration: 0.4 }}
                className="flex items-center gap-3 rounded-xl border border-line px-4 py-3"
              >
                <span className="grid place-items-center w-9 h-9 rounded-lg bg-blue-50 text-accent">
                  <Icon size={18} />
                </span>
                <div className="flex-1">
                  <div className="text-sm font-semibold text-ink">{s.label}</div>
                  <div className="text-xs text-muted">{s.note}</div>
                </div>
                <span className="text-xs font-mono text-muted">{i + 1}</span>
              </motion.div>
              {i < STAGES.length - 1 && (
                <motion.div
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  transition={{ delay: i * 0.25 + 0.15 }}
                  // Added 'py-2' for vertical breathing room and 'items-center'
                  className="flex justify-center items-center py-2 text-accent2"
                >
                  {/* Custom SVG for a longer, premium-looking arrow */}
                  <svg
                    width="24"
                    height="28"
                    viewBox="0 0 24 36"
                    fill="none"
                    stroke="currentColor"
                    strokeWidth="1.5"
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    className="opacity-80"
                  >
                    <line x1="12" y1="0" x2="12" y2="34"></line>
                    <polyline points="6 28 12 34 18 28"></polyline>
                  </svg>
                </motion.div>
              )}
            </React.Fragment>
          );
        })}
      </div>
    </div>
  );
}

function MetricCard({ label, value }) {
  return (
    <div className="card p-5">
      <div className="font-display text-3xl font-bold text-ink">{value}</div>
      <div className="text-sm text-muted mt-1">{label}</div>
    </div>
  );
}

export default function Landing() {
  const navigate = useNavigate();
  const [m, setM] = useState(null);

  useEffect(() => {
    api.metrics().then(setM).catch(() => setM(null));
  }, []);

  const fmt = (v) => (v == null ? "—" : v.toFixed ? v.toFixed(3) : v);

  return (
    <div className="space-y-16">
      <section className="grid md:grid-cols-2 gap-10 items-center pt-6">
        <div>

          <h1 className="font-display font-extrabold text-ink leading-tight
                         text-4xl sm:text-5xl mt-5">
            Search Results That Understand{" "}
            <span className="italic underline decoration-accent2 decoration-4 underline-offset-4">
              Relevance
            </span>
          </h1>
          <p className="text-muted text-lg mt-5 max-w-xl">
            RankWise combines retrieval, feature engineering, and machine learning
            ranking models to deliver more relevant search results across thousands
            of products.
          </p>
          <div className="flex flex-wrap gap-3 mt-7">
            <button onClick={() => navigate("/search")} className="btn-primary">
              Explore Platform
            </button>
            <button onClick={() => navigate("/ranking")} className="btn-ghost">
              View Ranking Pipeline
            </button>
          </div>
        </div>
        <Pipeline />
      </section>

      <section>
        <h2 className="font-display text-xl font-bold text-ink mb-4">
          Evaluated on held-out queries
        </h2>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <MetricCard label="NDCG@10" value={fmt(m?.["ndcg@10"])} />
          <MetricCard label="MAP" value={fmt(m?.map)} />
          <MetricCard label="MRR" value={fmt(m?.mrr)} />
          <MetricCard label="Precision@10" value={fmt(m?.["precision@10"])} />
        </div>
      </section>
    </div>
  );
}
