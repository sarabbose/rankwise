"""RankWise entrypoint.

    python run.py

Ensures the data + model exist (training on first run) and starts the API
on http://localhost:8000. The React frontend (npm start) talks to it.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "backend"))

import uvicorn  # noqa: E402
from main import app  # noqa: E402

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
