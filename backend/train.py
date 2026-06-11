"""End-to-end training pipeline.

Build DB -> mine queries -> per query (retrieve -> features -> grade labels)
-> split by query -> train XGBRanker -> evaluate -> seed search_logs ->
persist model, metrics.json and feature_importance.json.
"""
import json
from datetime import datetime, timedelta

import numpy as np

import database as db
import data_loader
import ranker
from evaluation import evaluate
from features import FEATURE_COLS, build_features, catalog_context
from retrieval import Retriever

METRICS_PATH = db.MODELS_DIR / "metrics.json"
IMPORTANCE_PATH = db.MODELS_DIR / "feature_importance.json"


def _build_groups(df, queries, top_k=50):
    """Return per-query (feature_df, labels) and the global catalog context."""
    retriever = Retriever(df)
    ctx = catalog_context(df)
    groups = []
    for q in queries:
        cands, sims = retriever.retrieve(q, top_k=top_k)
        if len(cands) < 5 or float(np.max(sims)) <= 0:
            continue
        feats = build_features(q, cands, sims, ctx)
        labels = data_loader.grade_relevance(feats)
        groups.append((q, feats, labels))
    return groups, retriever


def _seed_search_logs(conn, groups):
    """Simulate click/search history from the heuristic labels (analytics seed)."""
    now = datetime.utcnow()
    rng = np.random.default_rng(7)
    for rank, (q, feats, labels) in enumerate(groups):
        top = np.argsort(-feats["tfidf_cosine"].to_numpy())[:10]
        avg_rel = float(np.mean(labels[top])) / 4.0 if len(top) else 0.0
        success = int((labels[top] >= 2).any())
        freq = max(1, int(40 / (rank + 1)) + int(rng.integers(0, 4)))
        db.upsert_query(conn, q, inc=freq)
        for _ in range(min(freq, 12)):
            days = int(rng.integers(0, 30))
            ts = (now - timedelta(days=days)).isoformat()
            db.log_search(conn, q, len(labels), avg_rel, success, ts)


def main():
    print("[train] preparing database and catalog ...")
    df = data_loader.init_and_store()
    queries = data_loader.mine_queries(df)

    print(f"[train] building training set over {len(queries)} queries ...")
    groups, _ = _build_groups(df, queries)

    # split queries into train / test
    rng = np.random.default_rng(0)
    idx = rng.permutation(len(groups))
    split = max(1, int(0.8 * len(groups)))
    train_idx, test_idx = idx[:split], idx[split:]

    X_parts, y_parts, qids = [], [], []
    for qid, gi in enumerate(train_idx):
        _, feats, labels = groups[gi]
        X_parts.append(feats)
        y_parts.append(labels)
        qids.append(np.full(len(labels), qid))
    import pandas as pd
    X = pd.concat(X_parts, ignore_index=True)
    y = np.concatenate(y_parts)
    qid = np.concatenate(qids)

    print("[train] training ranking model ...")
    model, kind = ranker.train(X, y, qid)
    ranker.save(model)

    test_groups = [(groups[gi][1], groups[gi][2]) for gi in test_idx] or \
                  [(groups[gi][1], groups[gi][2]) for gi in train_idx[:5]]
    metrics = evaluate(lambda Xf: ranker.predict(model, Xf), test_groups)
    metrics["model"] = kind
    metrics["trained_at"] = datetime.utcnow().isoformat()
    METRICS_PATH.write_text(json.dumps(metrics, indent=2))
    IMPORTANCE_PATH.write_text(json.dumps(ranker.feature_importance(model), indent=2))

    print("[train] seeding search analytics ...")
    conn = db.get_conn()
    _seed_search_logs(conn, groups)
    conn.close()

    print(f"[train] done. model={kind}  metrics={metrics}")
    return metrics


if __name__ == "__main__":
    main()
