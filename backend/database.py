"""SQLite layer for RankWise: paths, schema, and small helpers.

The database is created automatically on first run (see train.py / run.py).
Three tables: products, queries, search_logs.
"""
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
MODELS_DIR = BASE_DIR / "models"
DB_PATH = DATA_DIR / "rankwise.db"

DATA_DIR.mkdir(exist_ok=True)
MODELS_DIR.mkdir(exist_ok=True)


def get_conn():
    """Return a SQLite connection usable across FastAPI worker threads."""
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_schema(conn, reset=False):
    cur = conn.cursor()
    if reset:
        cur.executescript(
            "DROP TABLE IF EXISTS products;"
            "DROP TABLE IF EXISTS queries;"
            "DROP TABLE IF EXISTS search_logs;"
        )
    cur.executescript(
        """
        CREATE TABLE IF NOT EXISTS products (
            product_id   INTEGER PRIMARY KEY,
            title        TEXT NOT NULL,
            category     TEXT,
            brand        TEXT,
            description  TEXT,
            price        REAL,
            rating       REAL,
            review_count INTEGER,
            popularity   REAL
        );

        CREATE TABLE IF NOT EXISTS queries (
            query_id  INTEGER PRIMARY KEY AUTOINCREMENT,
            text      TEXT UNIQUE NOT NULL,
            frequency INTEGER DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS search_logs (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            query         TEXT NOT NULL,
            results_count INTEGER,
            avg_relevance REAL,
            success       INTEGER,
            created_at    TEXT
        );
        """
    )
    conn.commit()


def store_products(conn, df):
    """Replace the products table with the given dataframe."""
    rows = df[
        ["product_id", "title", "category", "brand", "description",
         "price", "rating", "review_count", "popularity"]
    ].itertuples(index=False, name=None)
    cur = conn.cursor()
    cur.execute("DELETE FROM products")
    cur.executemany(
        "INSERT INTO products VALUES (?,?,?,?,?,?,?,?,?)", rows
    )
    conn.commit()


def upsert_query(conn, text, inc=1):
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO queries (text, frequency) VALUES (?, ?) "
        "ON CONFLICT(text) DO UPDATE SET frequency = frequency + ?",
        (text, inc, inc),
    )
    conn.commit()


def log_search(conn, query, results_count, avg_relevance, success, created_at):
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO search_logs (query, results_count, avg_relevance, success, created_at) "
        "VALUES (?,?,?,?,?)",
        (query, results_count, round(avg_relevance, 4), int(success), created_at),
    )
    conn.commit()


def load_products_df():
    """Load the product catalog back into a pandas DataFrame."""
    import pandas as pd
    conn = get_conn()
    df = pd.read_sql_query("SELECT * FROM products", conn)
    conn.close()
    return df
