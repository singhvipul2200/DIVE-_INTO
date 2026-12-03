from typing import List
import pandas as pd
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, ConfigDict
from src.website_analyzer import analyze_websites
router = APIRouter(prefix="/api/v1/leads",tags=["Lead Scoring"])
class LeadInput(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    lead_name: str = Field(...,alias="Lead Name",description="Name of the company")
    website_url: str = Field(default="",alias="Website",description="Company website URL, if available")
class LeadScoringRequest(BaseModel):leads: List[LeadInput]
@router.post("/analyze-selected")
def analyze_selected_leads(request: LeadScoringRequest):
    if not request.leads:raise HTTPException(status_code=400,detail="Please provide at least one lead.")
    # Convert API input into the DataFrame expected by website_analyzer.
    input_data = [
        {
            "Lead Name": lead.lead_name,
            "Website": lead.website_url or ""
        }
        for lead in request.leads
    ]
    leads_df = pd.DataFrame(input_data)
    try:
        # Analysis, parallel execution and scoring are handled
        # inside website_analyzer.py.
        analyzed_df = analyze_websites(leads_df)
        # Convert Pandas/NumPy values to JSON-compatible values.
        analyzed_df = analyzed_df.astype(object).where(pd.notna(analyzed_df),None)
        results = analyzed_df.to_dict(orient="records")
        return {
            "success": True,
            "total_leads": len(results),
            "data": results
        }
    except Exception as exc:
        raise HTTPException(status_code=500,detail=f"Lead scoring request failed: {str(exc)}")
