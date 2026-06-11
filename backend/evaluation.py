"""Ranking evaluation metrics.

Graded labels (0-4) drive NDCG. For binary metrics (MAP / MRR / P@K) a
candidate is "relevant" when its graded label >= 2.
"""
import numpy as np

REL_THRESHOLD = 2


def _dcg(rels, k):
    rels = np.asarray(rels[:k], dtype=float)
    discounts = np.log2(np.arange(2, len(rels) + 2))
    return float(np.sum((2 ** rels - 1) / discounts))


def ndcg_at_k(ordered_rels, k=10):
    ideal = sorted(ordered_rels, reverse=True)
    idcg = _dcg(ideal, k)
    return _dcg(ordered_rels, k) / idcg if idcg > 0 else 0.0


def precision_at_k(ordered_bin, k):
    top = ordered_bin[:k]
    return float(np.sum(top)) / k if k > 0 else 0.0


def average_precision(ordered_bin):
    hits, score = 0, 0.0
    for i, rel in enumerate(ordered_bin, start=1):
        if rel:
            hits += 1
            score += hits / i
    return score / hits if hits > 0 else 0.0


def reciprocal_rank(ordered_bin):
    for i, rel in enumerate(ordered_bin, start=1):
        if rel:
            return 1.0 / i
    return 0.0


def evaluate(predict_fn, groups):
    """groups: list of (feature_df, graded_labels). Returns averaged metrics."""
    ndcg, ap, rr, p5, p10 = [], [], [], [], []
    for X, labels in groups:
        scores = predict_fn(X)
        order = np.argsort(-scores)
        ordered = np.asarray(labels)[order]
        binary = (ordered >= REL_THRESHOLD).astype(int)
        ndcg.append(ndcg_at_k(ordered, 10))
        ap.append(average_precision(binary))
        rr.append(reciprocal_rank(binary))
        p5.append(precision_at_k(binary, 5))
        p10.append(precision_at_k(binary, 10))

    def m(x):
        return round(float(np.mean(x)), 4) if x else 0.0

    return {"ndcg@10": m(ndcg), "map": m(ap), "mrr": m(rr),
            "precision@5": m(p5), "precision@10": m(p10),
            "test_queries": len(groups)}
