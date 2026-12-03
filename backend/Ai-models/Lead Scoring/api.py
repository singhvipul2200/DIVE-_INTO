import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from routers.lead_score_router import router as scoring_router
# ==========================================================
# LOGGING CONFIGURATION
# ==========================================================
# Only warnings and errors will appear in terminal.
logging.basicConfig(level=logging.WARNING,format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)
# ==========================================================
# FASTAPI CONFIGURATION
# ==========================================================
app = FastAPI(
    title="AI Smart Lead Scoring and Website Analysis Model",
    description=("website analysis and lead scoring."),
    version="1.0.0"
)
app.add_middleware(CORSMiddleware,allow_origins=["http://localhost:3000","http://localhost:5173"],allow_credentials=True,allow_methods=["*"],allow_headers=["*"])
app.include_router(scoring_router)
# ==========================================================
# REQUEST MODEL
# ==========================================================
class LeadScoringRequest(BaseModel):
    lead_name: str = Field(..., min_length=1, max_length=150)
    website_url: str = Field(..., min_length=1, max_length=250)
# ==========================================================
# HEALTH CHECK ENDPOINTS
# ==========================================================

@app.get("/", tags=["System"])
def root():
    return {
        "status": "ok",
        "message": "Lead Scoring and Website Analysis is running.",
        "docs": "/docs"
    }
@app.get("/health", tags=["System"])
def health_check():
    return {
        "status": "ok",
        "service": "AI Smart Lead Scoring and Analysis",
        "version": "1.0.0"
    }
# ==========================================================
# RUN APPLICATION
# ==========================================================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "api:app",
        host="127.0.0.1",
        port=8000,
        reload=False,
        log_level="warning",
        access_log=False
    )
