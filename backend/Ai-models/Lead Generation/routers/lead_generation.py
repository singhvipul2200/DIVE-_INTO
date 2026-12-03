import logging
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Any
from src.lead_search_engine import search_leads
from src.deduplication import remove_duplicates

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1/leads",
    tags=["Lead Generation"],
)


class LeadGenerationRequest(BaseModel):
    location: str = Field(..., min_length=1, max_length=150)
    industry: str = Field(..., min_length=1, max_length=150)
    num_leads: int = Field(..., ge=1, le=100)

    existing_leads: list[dict[str, Any]] = Field(
        default_factory=list
    )


@router.post("/generate")
def generate_leads(request: LeadGenerationRequest):
    location = request.location.strip()
    industry = request.industry.strip()
    requested = request.num_leads

    if not location or not industry:
        raise HTTPException(
            status_code=422,
            detail="Location and industry cannot be empty.",
        )

    # STEP 1: Fetch leads from SerpAPI.
    try:
        new_leads = search_leads(
            location,
            industry,
            requested,
            existing_leads=request.existing_leads,
        )

        if new_leads is None:
            new_leads = []

    except Exception as exc:
        logger.exception("Lead search failed")
        raise HTTPException(
            status_code=502,
            detail=f"Lead search failed: {type(exc).__name__}: {exc}",
        ) from exc

    # STEP 2: Normalize result format.
    if hasattr(new_leads, "to_dict"):
        new_leads = new_leads.fillna("").to_dict(
            orient="records"
        )
    elif isinstance(new_leads, dict):
        new_leads = [new_leads]

    if not new_leads:
        return {
            "success": True,
            "message": "No leads found.",
            "summary": {
                "requested_leads": requested,
                "searched_leads": 0,
                "duplicate_count": 0,
                "new_count": 0,
                "returned_leads": 0,
            },
            "data": [],
        }

    # STEP 3: Remove duplicates.
    try:
        unique, duplicates, duplicate_count, new_count = (
            remove_duplicates(
                new_leads,
                existing_leads=request.existing_leads,
            )
        )

        unique_records = unique.fillna("").to_dict(
            orient="records"
        )

    except Exception as exc:
        logger.exception("Deduplication failed")
        raise HTTPException(
            status_code=500,
            detail=f"Deduplication failed: {type(exc).__name__}: {exc}",
        ) from exc

    except Exception as exc:
        logger.exception("Lead export failed")
        raise HTTPException(
            status_code=500,
            detail=f"Lead export failed: {type(exc).__name__}: {exc}",
        ) from exc

    # STEP 5: Return unique leads.
    return {
        "success": True,
        "message": "Lead generation completed.",
        "summary": {
            "requested_leads": requested,
            "searched_leads": len(new_leads),
            "duplicate_count": int(duplicate_count),
            "new_count": int(new_count),
            "returned_leads": len(unique_records),
        },
        "data": unique_records,
    }
