
from typing import List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


Status = Literal["WON", "LOST", "OPEN", "UNKNOWN"]


class PredictRequest(BaseModel):
    """Flat CRM input contract: ten supported input fields."""

    model_config = ConfigDict(extra="forbid")

    lead_id: str = Field(min_length=1, max_length=128)

    client_budget: Optional[float] = Field(
        ge=0,
        description="Client budget; use null if not disclosed."
    )

    industry_type: str = Field(min_length=1, max_length=120)

    meeting_count: int = Field(ge=0, le=1000)

    sales_stage: str = Field(min_length=1, max_length=60)

    priority: str = Field(min_length=1, max_length=40)

    client_pain_points: str = Field(max_length=2000)

    motive_summary: str = Field(max_length=2000)

    recommended_actions: str = Field(max_length=2000)

    reminder_status: str = Field(max_length=60)

    @field_validator(
        "lead_id",
        "industry_type",
        "sales_stage",
        "priority"
    )
    @classmethod
    def not_blank(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("must not be blank")

        return value


class Factor(BaseModel):
    factor: str

    influence: Literal[
        "positive",
        "negative",
        "neutral"
    ]

    points: float

    explanation: str


class PredictResponse(BaseModel):
    """Supports both normal prediction and terminal WON/LOST results."""

    lead_id: str

    conversion_probability: Optional[str] = None

    conversion_risk: Optional[str] = None

    conversion_score: Optional[float] = None

    predicted_outcome: Literal[
        "Likely to Convert",
        "Unlikely to Convert",
        "Converted",
        "Not Converted"
    ]

    risk_category: Literal[
        "Low",
        "Moderate",
        "High",
        "Very High",
        "Not Applicable"
    ]

    crm_conversion_status: Optional[Status] = None

    status_source: Optional[str] = None

    key_conversion_factors: List[Factor] = Field(
        default_factory=list
    )

    recommended_next_action: Optional[str] = None

    analysis_mode: Optional[str] = None

    llm_status: Optional[str] = None

    model_version: Optional[str] = None

    model_type: Optional[str] = None

    confidence_note: Optional[str] = None


# from typing import List, Literal, Optional

# from pydantic import BaseModel, ConfigDict, Field, field_validator

# Status = Literal["WON", "LOST", "OPEN", "UNKNOWN"]


# class PredictRequest(BaseModel):
#     """Flat CRM input contract: exactly the ten fields supplied by the user."""
#     model_config = ConfigDict(extra="forbid")

#     lead_id: str = Field(min_length=1, max_length=128)
#     client_budget: Optional[float] = Field(ge=0, description="Client budget; use null if not disclosed.")
#     industry_type: str = Field(min_length=1, max_length=120)
#     meeting_count: int = Field(ge=0, le=1000)
#     sales_stage: str = Field(min_length=1, max_length=60)
#     priority: str = Field(min_length=1, max_length=40)
#     client_pain_points: str = Field(max_length=2000)
#     motive_summary: str = Field(max_length=2000)
#     recommended_actions: str = Field(max_length=2000)
#     reminder_status: str = Field(max_length=60)

#     @field_validator("lead_id", "industry_type", "sales_stage", "priority")
#     @classmethod
#     def not_blank(cls, value: str) -> str:
#         value = value.strip()
#         if not value:
#             raise ValueError("must not be blank")
#         return value


# class Factor(BaseModel):
#     factor: str
#     influence: Literal["positive", "negative", "neutral"]
#     points: float
#     explanation: str


# class PredictResponse(BaseModel):
#     conversion_probability: str
#     conversion_risk: str
#     predicted_outcome: Literal[
#         "Likely to Convert",
#         "Unlikely to Convert"
#     ]
#     risk_category: Literal[
#         "Low",
#         "Moderate",
#         "High",
#         "Very High"
#     ]
