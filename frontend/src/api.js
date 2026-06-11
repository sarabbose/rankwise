const BASE = process.env.REACT_APP_API || "http://localhost:8000/api";

async function request(path, options) {
  const res = await fetch(`${BASE}${path}`, options);
  if (!res.ok) throw new Error(`API ${path} failed: ${res.status}`);
  return res.json();
}

export const api = {
  stats: () => request("/stats"),
  metrics: () => request("/metrics"),
  importance: () => request("/feature-importance"),
  analytics: () => request("/analytics"),
  search: (query, topN = 12) =>
    request("/search", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ query, top_n: topN }),
    }),
};
