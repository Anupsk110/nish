"""Convenience entrypoint for running the backend.

This file exists so you can run `python main.py` from the repo root,
which starts the FastAPI server defined in `backend/main.py`.
"""

import uvicorn

if __name__ == "__main__":
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)
