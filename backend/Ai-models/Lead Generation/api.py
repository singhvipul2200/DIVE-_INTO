import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers.lead_generation import router as generation_router
# ==========================================================
# LOGGING CONFIGURATION
# ==========================================================
logging.basicConfig(level=logging.WARNING,format="%(levelname)s: %(message)s",)
logger = logging.getLogger(__name__)
# ==========================================================
# FASTAPI CONFIGURATION
# ==========================================================
app = FastAPI(
    title="AI Smart Lead Generation API",
    description="API for lead generation and deduplication.",
    version="1.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# ==========================================================
# ROUTER REGISTRATION
# ==========================================================
app.include_router(generation_router)
# ==========================================================
# HEALTH CHECK ENDPOINTS
# ==========================================================
@app.get("/", tags=["System"])
def root():
    return {
        "status": "ok",
        "message": "AI Smart Lead Generation API is running.",
        "docs": "/docs",
    }
@app.get("/health", tags=["System"])
def health_check():
    return {
        "status": "ok",
        "service": "AI Smart Lead Generation API",
        "version": "1.0.0",
    }
# ==========================================================
# RUN APPLICATION
# ==========================================================
if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "api:app",
        host="127.0.0.1",
        port=8001,
        reload=False,
        log_level="warning",
        access_log=False,
    )