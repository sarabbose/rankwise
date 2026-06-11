"""FastAPI service for RankWise.

On startup it ensures the database and model exist (training on first run),
then serves the search + analytics endpoints used by the React frontend.
"""
import json
from contextlib import asynccontextmanager
from datetime import datetime

import numpy as np
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

import database as db
import ranker
import train
from data_loader import REL_WEIGHTS
from features import build_features, catalog_context
from retrieval import Retriever

STATE = {}


def _ensure_ready():
    artifacts = [db.DB_PATH, ranker.MODEL_PATH, train.METRICS_PATH]
    if not all(p.exists() for p in artifacts):
        print("[startup] artifacts missing — running training pipeline ...")
        train.main()


def _load_state():
    df = db.load_products_df()
    df["text"] = (df["title"] + " " + df["category"] + " " +
                  df["brand"] + " " + df["description"])
    STATE["df"] = df
    STATE["ctx"] = catalog_context(df)
    STATE["retriever"] = Retriever(df)
    STATE["model"] = ranker.load()
    STATE["metrics"] = json.loads(train.METRICS_PATH.read_text())
    STATE["importance"] = json.loads(train.IMPORTANCE_PATH.read_text())


@asynccontextmanager
async def lifespan(app: FastAPI):
    _ensure_ready()
    _load_state()
    yield


app = FastAPI(title="RankWise API", version="1.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"],
)


class SearchRequest(BaseModel):
    query: str
    top_n: int = 12


@app.get("/api/stats")
def stats():
    conn = db.get_conn()
    cur = conn.cursor()
    products = cur.execute("SELECT COUNT(*) FROM products").fetchone()[0]
    searches = cur.execute("SELECT COUNT(*) FROM search_logs").fetchone()[0]
    queries = cur.execute("SELECT COUNT(*) FROM queries").fetchone()[0]
    avg_rel = cur.execute("SELECT AVG(avg_relevance) FROM search_logs").fetchone()[0]
    conn.close()
    return {
        "products_indexed": products,
        "searches_logged": searches,
        "queries_processed": queries,
        "avg_relevance_score": round(avg_rel or 0.0, 3),
    }


@app.post("/api/search")
def search(req: SearchRequest):
    query = req.query.strip()
    if not query:
        return {"query": query, "results": []}

    cands, sims = STATE["retriever"].retrieve(query, top_k=50)
    feats = build_features(query, cands, sims, STATE["ctx"])
    scores = ranker.predict(STATE["model"], feats)

    order = np.argsort(-scores)[: req.top_n]
    smin, smax = float(scores.min()), float(scores.max())
    span = (smax - smin) + 1e-9

    results = []
    for rank, i in enumerate(order, start=1):
        row = cands.iloc[i]
        rel = (scores[i] - smin) / span  # 0..1 display score
        # explainability: weighted contributions (same blend as labels)
        sim_c = REL_WEIGHTS["tfidf"] * float(sims[i])
        rate_c = REL_WEIGHTS["rating"] * (float(row["rating"]) / 5.0)
        pop_c = REL_WEIGHTS["popularity"] * float(row["popularity"])
        results.append({
            "rank": rank,
            "product_id": int(row["product_id"]),
            "title": row["title"],
            "category": row["category"],
            "brand": row["brand"],
            "price": round(float(row["price"]), 2),
            "rating": round(float(row["rating"]), 1),
            "review_count": int(row["review_count"]),
            "relevance_score": round(float(rel), 3),
            "similarity_score": round(float(sims[i]), 3),
            "rating_contribution": round(rate_c, 3),
            "popularity_contribution": round(pop_c, 3),
            "similarity_contribution": round(sim_c, 3),
        })

    # log the search for analytics
    avg_rel = float(np.mean([r["relevance_score"] for r in results])) if results else 0.0
    success = int(any(r["similarity_score"] > 0.05 for r in results))
    conn = db.get_conn()
    db.upsert_query(conn, query, inc=1)
    db.log_search(conn, query, len(results), avg_rel, success,
                  datetime.utcnow().isoformat())
    conn.close()

    return {"query": query, "count": len(results), "avg_relevance": round(avg_rel, 3),
            "results": results}


@app.get("/api/metrics")
def metrics():
    return STATE["metrics"]


@app.get("/api/feature-importance")
def feature_importance():
    return {"features": STATE["importance"]}


@app.get("/api/analytics")
def analytics():
    conn = db.get_conn()
    cur = conn.cursor()
    popular = cur.execute(
        "SELECT text AS query, frequency FROM queries "
        "WHERE frequency > 0 ORDER BY frequency DESC LIMIT 10"
    ).fetchall()
    total = cur.execute("SELECT COUNT(*) FROM search_logs").fetchone()[0]
    success = cur.execute("SELECT AVG(success) FROM search_logs").fetchone()[0]
    avg_rel = cur.execute("SELECT AVG(avg_relevance) FROM search_logs").fetchone()[0]
    trend = cur.execute(
        "SELECT substr(created_at,1,10) AS day, COUNT(*) AS searches "
        "FROM search_logs GROUP BY day ORDER BY day"
    ).fetchall()
    conn.close()
    return {
        "popular_queries": [dict(r) for r in popular],
        "search_volume": total,
        "success_rate": round((success or 0.0) * 100, 1),
        "avg_relevance": round(avg_rel or 0.0, 3),
        "trend": [dict(r) for r in trend],
    }
