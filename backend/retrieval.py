"""Module 1 — Candidate Retrieval.

Query -> TF-IDF -> cosine similarity -> top-K candidates.
TfidfVectorizer L2-normalizes rows, so a linear kernel equals cosine
similarity (and is faster).
"""
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel


class Retriever:
    def __init__(self, df):
        self.df = df.reset_index(drop=True)
        self.vectorizer = TfidfVectorizer(
            lowercase=True, stop_words="english",
            ngram_range=(1, 2), min_df=1, max_features=40000,
        )
        self.matrix = self.vectorizer.fit_transform(self.df["text"])

    def retrieve(self, query, top_k=50):
        """Return (candidates_df, cosine_similarities) for the top-K matches."""
        q_vec = self.vectorizer.transform([query])
        sims = linear_kernel(q_vec, self.matrix).ravel()
        k = min(top_k, len(sims))
        # top-k by similarity (descending)
        idx = np.argpartition(-sims, k - 1)[:k]
        idx = idx[np.argsort(-sims[idx])]
        cands = self.df.iloc[idx].copy().reset_index(drop=True)
        return cands, sims[idx]
