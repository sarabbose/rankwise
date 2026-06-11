"""Module 2 — Feature Engineering.

Builds the feature matrix used by both training and serving so the two paths
stay consistent. Behavioral features (CTR / conversion) are simulated
deterministically from rating + popularity, so they are reproducible.
"""
import numpy as np
import pandas as pd

# canonical feature order used everywhere
FEATURE_COLS = [
    "tfidf_cosine",      # text: cosine similarity on TF-IDF
    "keyword_overlap",   # text: shared tokens between query and title
    "overlap_ratio",     # text: shared tokens / query length
    "query_length",      # text: number of query tokens
    "title_length",      # text: number of title tokens
    "rating",            # product
    "review_log",        # product: log1p(review_count)
    "price_norm",        # product: catalog-normalized price
    "popularity",        # product
    "sim_ctr",           # behavioral: simulated click-through rate
    "sim_conversion",    # behavioral: simulated conversion score
]


def catalog_context(df):
    """Global stats used to normalize features identically at train/serve."""
    return {
        "price_min": float(df["price"].min()),
        "price_max": float(df["price"].max()),
        "review_log_max": float(np.log1p(df["review_count"].max())),
    }


def build_features(query, cands, sims, ctx):
    """Return a feature DataFrame aligned to FEATURE_COLS for one query."""
    q_tokens = [t for t in str(query).lower().split() if t]
    q_set = set(q_tokens)
    q_len = max(len(q_set), 1)

    titles = cands["title"].str.lower().str.split()
    overlap = titles.apply(lambda ts: len(q_set.intersection(ts)))
    title_len = titles.apply(len)

    rating = cands["rating"].astype(float)
    review_log = np.log1p(cands["review_count"].astype(float))
    pop = cands["popularity"].astype(float)

    price_range = (ctx["price_max"] - ctx["price_min"]) + 1e-9
    price_norm = (cands["price"].astype(float) - ctx["price_min"]) / price_range

    # deterministic behavioral simulation (no randomness)
    sim_ctr = (0.05 + 0.5 * (rating / 5.0) + 0.45 * pop).clip(0, 1)
    sim_conversion = (sim_ctr * (0.2 + 0.3 * (rating / 5.0))).clip(0, 1)

    feats = pd.DataFrame({
        "tfidf_cosine": np.asarray(sims, dtype=float),
        "keyword_overlap": overlap.astype(float).to_numpy(),
        "overlap_ratio": (overlap / q_len).astype(float).to_numpy(),
        "query_length": float(q_len),
        "title_length": title_len.astype(float).to_numpy(),
        "rating": rating.to_numpy(),
        "review_log": review_log.to_numpy(),
        "price_norm": price_norm.to_numpy(),
        "popularity": pop.to_numpy(),
        "sim_ctr": sim_ctr.to_numpy(),
        "sim_conversion": sim_conversion.to_numpy(),
        # keep raw review_count around for relevance grading (dropped before model)
        "review_count": cands["review_count"].astype(float).to_numpy(),
    })
    return feats
