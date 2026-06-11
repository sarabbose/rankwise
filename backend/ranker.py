"""Module 3 — Learning to Rank.

Primary model: XGBRanker (objective rank:ndcg), trained with query groups.
If the ranking objective fails for any reason (version/data), we fall back to
XGBRegressor so the pipeline always produces a working model.
"""
import joblib
import numpy as np
from xgboost import XGBRanker, XGBRegressor

from features import FEATURE_COLS
from database import MODELS_DIR

MODEL_PATH = MODELS_DIR / "ranker.joblib"

_PARAMS = dict(n_estimators=300, max_depth=5, learning_rate=0.1,
               subsample=0.9, colsample_bytree=0.9, random_state=42)


def train(X, y, qid):
    """Train on feature matrix X (DataFrame), labels y, and query ids qid.

    Rows must be grouped by qid; we sort to guarantee that.
    """
    order = np.argsort(qid, kind="stable")
    X, y, qid = X.iloc[order], np.asarray(y)[order], np.asarray(qid)[order]
    Xv = X[FEATURE_COLS].to_numpy()
    try:
        model = XGBRanker(objective="rank:ndcg", **_PARAMS)
        model.fit(Xv, y, qid=qid)
        kind = "XGBRanker"
    except Exception as exc:  # pragma: no cover - safety fallback
        print(f"[ranker] XGBRanker unavailable ({exc}); using XGBRegressor")
        model = XGBRegressor(objective="reg:squarederror", **_PARAMS)
        model.fit(Xv, y)
        kind = "XGBRegressor"
    return model, kind


def predict(model, X):
    return model.predict(X[FEATURE_COLS].to_numpy())


def feature_importance(model):
    imp = getattr(model, "feature_importances_", None)
    if imp is None:
        return []
    pairs = sorted(zip(FEATURE_COLS, imp.tolist()), key=lambda p: -p[1])
    return [{"feature": f, "importance": round(float(v), 4)} for f, v in pairs]


def save(model):
    joblib.dump(model, MODEL_PATH)


def load():
    return joblib.load(MODEL_PATH)
