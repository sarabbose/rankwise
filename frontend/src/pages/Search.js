import React, { useState } from "react";
import { motion } from "framer-motion";
import { Search as SearchIcon, Star } from "lucide-react";
import { api } from "../api";

const EXAMPLES = ["wireless headphones", "running shoes", "air fryer", "coffee maker"];

function Bar({ label, value, color }) {
  return (
    <div className="flex items-center gap-2">
      <span className="text-xs text-muted w-24 shrink-0">{label}</span>
      <div className="flex-1 h-1.5 rounded-full bg-gray-100 overflow-hidden">
        <div className="h-full rounded-full"
             style={{ width: `${Math.min(100, value * 100)}%`, background: color }} />
      </div>
      <span className="text-xs font-mono text-ink w-10 text-right">
        {value.toFixed(2)}
      </span>
    </div>
  );
}

function ResultCard({ r, i }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: i * 0.04 }}
      className="card p-5"
    >
      <div className="flex items-start justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <span className="text-xs font-mono text-muted">#{r.rank}</span>
            <span className="text-xs font-medium text-accent bg-blue-50 rounded-full px-2 py-0.5">
              {r.category}
            </span>
          </div>
          <h3 className="font-semibold text-ink mt-1.5">{r.title}</h3>
          <div className="flex items-center gap-3 text-sm text-muted mt-1">
            <span>{r.brand}</span>
            <span className="text-ink font-semibold">${r.price}</span>
            <span className="flex items-center gap-1">
              <Star size={13} className="text-warning fill-warning" />
              {r.rating} · {r.review_count.toLocaleString()} reviews
            </span>
          </div>
        </div>
        <div className="text-right shrink-0">
          <div className="font-display text-2xl font-bold text-ink">
            {r.relevance_score.toFixed(2)}
          </div>
          <div className="text-xs text-muted">relevance</div>
        </div>
      </div>
      <div className="mt-4 space-y-1.5 border-t border-line pt-3">
        <Bar label="Similarity" value={r.similarity_contribution} color="#2563EB" />
        <Bar label="Rating" value={r.rating_contribution} color="#10B981" />
        <Bar label="Popularity" value={r.popularity_contribution} color="#60A5FA" />
      </div>
    </motion.div>
  );
}

export default function SearchPage() {
  const [query, setQuery] = useState("");
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);

  async function run(q) {
    const term = (q ?? query).trim();
    if (!term) return;
    setQuery(term);
    setLoading(true);
    try {
      setData(await api.search(term));
    } catch {
      setData({ results: [] });
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="space-y-6">
      <header className="text-center max-w-2xl mx-auto">
        <h1 className="font-display text-3xl font-bold text-ink">Search</h1>
        <p className="text-muted mt-1">
          Enter a query — results are ranked by a trained XGBoost model.
        </p>
      </header>

      <div className="max-w-2xl mx-auto">
        <div className="flex items-center gap-2 card px-4 py-2.5">
          <SearchIcon size={20} className="text-muted" />
          <input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && run()}
            placeholder="Search for products…"
            className="flex-1 outline-none text-ink placeholder:text-muted py-1.5"
          />
          <button onClick={() => run()} className="btn-primary !py-1.5 !px-4 text-sm">
            Search
          </button>
        </div>
        <div className="flex flex-wrap gap-2 mt-3 justify-center">
          {EXAMPLES.map((e) => (
            <button key={e} onClick={() => run(e)}
                    className="text-xs text-muted border border-line rounded-full px-3 py-1 hover:bg-gray-50">
              {e}
            </button>
          ))}
        </div>
      </div>

      {loading && <p className="text-center text-muted">Ranking results…</p>}

      {data && !loading && (
        <div className="space-y-3 max-w-3xl mx-auto">
          {data.results.length > 0 && (
            <p className="text-sm text-muted">
              {data.count} results · avg relevance {data.avg_relevance}
            </p>
          )}
          {data.results.map((r, i) => <ResultCard key={r.product_id} r={r} i={i} />)}
          {data.results.length === 0 && (
            <p className="text-center text-muted">No matching products found.</p>
          )}
        </div>
      )}
    </div>
  );
}
