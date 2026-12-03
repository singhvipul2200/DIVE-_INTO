"""Lead Conversion Prediction API entrypoint.

Allows running directly via:
    python main.py
or
    uvicorn app.main:app --reload
"""
import os
import uvicorn
from app.main import app

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    uvicorn.run("app.main:app", host="127.0.0.1", port=port, reload=True)
