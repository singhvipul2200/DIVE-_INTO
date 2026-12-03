import logging
import os

from fastapi import APIRouter, HTTPException

from app import service
from app.schemas import PredictRequest, PredictResponse
from app.scoring import CUTS, LIKELY_CUTOFF, MODEL_TYPE, MODEL_VERSION

log = logging.getLogger(__name__)
router = APIRouter()  # the gateway can mount this with prefix="/api/v1/lead-conversion"


@router.get("/health", tags=["General"])
def health():
    return {"status": "healthy", "llm_required": False}


@router.get("/model-info", tags=["General"])
def model_info():
    return {"model_version": MODEL_VERSION, "model_type": MODEL_TYPE, "llm_required": False,
            "category_cutoffs": {name: cut for cut, name in CUTS}, "likely_to_convert_cutoff": LIKELY_CUTOFF,
            "note": "Heuristic score, not calibrated. WON/LOST deals return a null score."}


@router.post("/predict", response_model=PredictResponse, tags=["Prediction"])
def predict(req: PredictRequest):
    try:
        return service.predict(req.model_dump())
    except Exception:
        log.exception("prediction failed")
        raise HTTPException(status_code=500, detail="Prediction failed. Check the server logs.")
