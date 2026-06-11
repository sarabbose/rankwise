"""Load, clean and normalize the catalog, mine queries, and grade relevance.

Relevance labels are NOT random. Each candidate gets a graded label (0-4)
from a documented weighted blend of signals, normalized within the candidate
set of its query:

    score = 0.45 * tfidf_similarity
          + 0.20 * rating
          + 0.15 * review_count (log)
          + 0.10 * popularity
          + 0.10 * keyword_overlap_ratio

Score thresholds -> grades {0,1,2,3,4}. See README for the full rationale.
"""
import re
from collections import Counter

import numpy as np
import pandas as pd

import database as db
import dataset_setup

REL_WEIGHTS = {
    "tfidf": 0.45, "rating": 0.20, "reviews": 0.15,
    "popularity": 0.10, "overlap": 0.10,
}
STOPWORDS = {"the", "a", "an", "and", "or", "for", "with", "of", "to", "in"}


def load_clean_products():
    """Read the catalog CSV, clean missing values and normalize fields."""
    dataset_setup.build_dataset()
    df = pd.read_csv(dataset_setup.CSV_PATH)

    df["title"] = df["title"].fillna("").astype(str).str.strip()
    df = df[df["title"] != ""].copy()
    df["category"] = df["category"].fillna("General").astype(str).str.strip()
    df["brand"] = df["brand"].fillna("Generic").astype(str).str.strip()
    df["description"] = df["description"].fillna(df["title"]).astype(str)

    df["price"] = pd.to_numeric(df["price"], errors="coerce")
    df["price"] = df["price"].fillna(df["price"].median()).clip(lower=1.0).round(2)
    df["rating"] = pd.to_numeric(df["rating"], errors="coerce").fillna(3.5).clip(0, 5)
    df["review_count"] = (
        pd.to_numeric(df["review_count"], errors="coerce").fillna(0).clip(lower=0).astype(int)
    )

    df = df.drop_duplicates(subset=["title"]).reset_index(drop=True)

    # popularity = rating strength weighted by review volume, min-max scaled
    raw = (df["rating"] / 5.0) * np.log1p(df["review_count"])
    df["popularity"] = ((raw - raw.min()) / (raw.max() - raw.min() + 1e-9)).round(4)

    df["product_id"] = np.arange(1, len(df) + 1)
    df["text"] = (df["title"] + " " + df["category"] + " " +
                  df["brand"] + " " + df["description"])
    return df


def mine_queries(df, max_queries=60):
    """Build realistic training queries from the data (category names + the
    most frequent two-word phrases in product titles). Dataset-agnostic."""
    queries = []
    # category names are natural broad queries
    for cat in df["category"].value_counts().head(8).index:
        queries.append(cat.lower())

    bigrams = Counter()
    token_re = re.compile(r"[a-z]+")
    for title in df["title"].str.lower():
        toks = [t for t in token_re.findall(title) if t not in STOPWORDS and len(t) > 2]
        for a, b in zip(toks, toks[1:]):
            bigrams[f"{a} {b}"] += 1
    for phrase, _ in bigrams.most_common(max_queries):
        queries.append(phrase)

    # de-duplicate, keep order
    seen, out = set(), []
    for q in queries:
        if q not in seen:
            seen.add(q)
            out.append(q)
    return out[:max_queries]


def grade_relevance(feats):
    """Turn a candidate feature frame into graded relevance labels (0-4).

    Normalization is done within the candidate set (relative relevance),
    which is the standard framing for learning-to-rank.
    """
    def norm(s):
        s = s.astype(float)
        return (s - s.min()) / (s.max() - s.min() + 1e-9)

    score = (
        REL_WEIGHTS["tfidf"] * norm(feats["tfidf_cosine"])
        + REL_WEIGHTS["rating"] * norm(feats["rating"])
        + REL_WEIGHTS["reviews"] * norm(np.log1p(feats["review_count"]))
        + REL_WEIGHTS["popularity"] * norm(feats["popularity"])
        + REL_WEIGHTS["overlap"] * norm(feats["overlap_ratio"])
    )
    bins = [0.0, 0.2, 0.4, 0.6, 0.8, 1.01]
    labels = pd.cut(score, bins=bins, labels=[0, 1, 2, 3, 4],
                    include_lowest=True).astype(int)
    return labels.to_numpy()


def init_and_store():
    """Create the database fresh and store products + mined queries."""
    df = load_clean_products()
    conn = db.get_conn()
    db.init_schema(conn, reset=True)
    db.store_products(conn, df)
    for q in mine_queries(df):
        db.upsert_query(conn, q, inc=0)
    conn.close()
    return df
