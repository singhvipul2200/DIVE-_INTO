"""
Conversation Intelligence AI
---------------------------
APIs:
1. GET  /health
2. POST /analyze-conversation
3. POST /ask-conversation

Responsibilities:
- Analyze the submitted conversation.
- Return all existing conversation analysis fields.
- Calculate follow-up days from the detected priority.
- Calculate reminder details for the API response only.
- Answer questions using the submitted conversation.

No separate notification, toast, popup, or reminder API.
No database connection or previous conversation history.
"""
import logging
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import Optional
from schemas.conversation_analysis import (ConversationAnalysisResponse,Reminder,)
from services.followup_rules import get_follow_up_days
from services.llm_client import (MissingAPIKeyError,RateLimitError,analyze_conversation,ask_question,)
from services.reminder_service import compute_reminder
from services.utils import normalize_bde_id, normalize_lead_id
# ==================================================
# LOGGING
# ==================================================
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ==================================================
# FASTAPI APPLICATION
# ==================================================
app = FastAPI(
    title="Conversation Intelligence AI",
    description=(
        "AI-powered conversation analysis and question answering, "
        "including follow-up information in the analysis response."
    ),
    version="1.0.0",
)
# ==================================================
# CORS CONFIGURATION
# ==================================================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict to trusted origins in production.
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
# ==================================================
# REQUEST AND RESPONSE SCHEMAS
# ==================================================
class AnalyzeRequest(BaseModel):
    lead_id: str = Field(..., min_length=1)
    bde_id: Optional[str] = None
    conversation_text: str = Field(..., min_length=1)
class AskRequest(BaseModel):
    conversation_text: str = Field(..., min_length=1)
    question: str = Field(..., min_length=1)
class AskResponse(BaseModel):
    answer: str
# ==================================================
# EXCEPTION HANDLERS
# ==================================================

@app.exception_handler(RateLimitError)
async def rate_limit_exception_handler(request: Request,exc: RateLimitError,):
    logger.warning("AI provider rate limit reached.")
    return JSONResponse(
        status_code=429,
        content={
            "detail": (
                "AI service rate limit reached. "
                "Please try again later."
            )
        },
    )
@app.exception_handler(MissingAPIKeyError)
async def missing_api_key_exception_handler(request: Request,exc: MissingAPIKeyError,):
    logger.error("AI API key is missing or not configured.")
    return JSONResponse(
        status_code=500,
        content={
            "detail": "AI service configuration is incomplete."
        },
    )
# ==================================================
# HEALTH CHECK API
# ==================================================
@app.get("/health", tags=["Health"])
def health_check():
    return {
        "status": "healthy",
        "service": "Conversation Intelligence AI",
        "version": "1.0.0",
    }
# ==================================================
# CONVERSATION ANALYSIS API
# ==================================================
@app.post(
    "/analyze-conversation",
    response_model=ConversationAnalysisResponse,
    tags=["Conversation Analysis"],
)
def analyze_conversation_endpoint(request: AnalyzeRequest):
    """
    Analyze the supplied conversation and return the complete
    analysis, follow-up interval, and reminder information.

    Reminder information is part of this response only.
    This endpoint does not send notifications or display popups.
    """

    lead_id = normalize_lead_id(request.lead_id)

    bde_id = (
        normalize_bde_id(request.bde_id)
        if request.bde_id and request.bde_id.strip()
        else None
    )

    conversation_text = request.conversation_text.strip()

    if not lead_id:
        raise HTTPException(
            status_code=422,
            detail="lead_id must contain a valid identifier."
        )

    if not conversation_text:
        raise HTTPException(
            status_code=422,
            detail="conversation_text cannot be empty."
        )
        
    try:
        # 1. Analyze the conversation using the existing AI service.
        llm_output = analyze_conversation(conversation_text)
        if llm_output is None:
            raise HTTPException(status_code=502,detail="The AI returned no analysis. Please try again.",)
        # 2. Calculate follow-up interval from the AI priority.
        follow_up_days = get_follow_up_days(llm_output.priority)
        # 3. Calculate reminder details for the response only.
        reminder_result = compute_reminder(llm_output.scheduled_followup_date,llm_output.scheduled_followup_time,)
        # 4. Preserve all existing AI analysis fields.
        response_data = llm_output.model_dump()
        # 5. Add the calculated fields and CRM identifiers.
        response_data.update(
            {
                "follow_up_days": follow_up_days,
                "reminder": Reminder(**reminder_result.to_dict()),
                "lead_id": lead_id,
                "bde_id": bde_id,
                "history_used": 0,
            }
        )

        # 6. Validate and return the complete response.
        return ConversationAnalysisResponse(**response_data)
    except (RateLimitError, MissingAPIKeyError):
        raise
    except HTTPException:
        raise
    except ValueError as exc:
        logger.exception("Conversation analysis response was invalid.")
        raise HTTPException(
            status_code=502,
            detail=(
                "The AI returned an invalid response. "
                "Please try again."
            ),
        ) from exc

    except RuntimeError as exc:
        logger.exception("Conversation analysis failed.")
        raise HTTPException(
            status_code=502,
            detail="The AI service is temporarily unavailable.",
        ) from exc

    except Exception as exc:
        logger.exception("Unexpected conversation analysis error.")

        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred during analysis.",
        ) from exc
# ==================================================
# CONVERSATION QUESTION-ANSWER API
# ==================================================
@app.post(
    "/ask-conversation",
    response_model=AskResponse,
    tags=["Conversation Q&A"],
)
def ask_conversation_endpoint(request: AskRequest):
    """Answer a question using the conversation provided in this request."""

    conversation_text = request.conversation_text.strip()
    question = request.question.strip()

    if not conversation_text:
        raise HTTPException(status_code=422,detail="conversation_text cannot be empty.",)
    if not question:raise HTTPException(status_code=422,detail="question cannot be empty.",)

    try:
        answer = ask_question(conversation_text=conversation_text,question=question,)

        if not isinstance(answer, str) or not answer.strip():
            raise HTTPException(status_code=502,detail="The AI returned no answer. Please try again.",)

        return AskResponse(answer=answer.strip())
    except (RateLimitError, MissingAPIKeyError):raise
    except HTTPException:raise
    except ValueError as exc:
        logger.exception("Question-answering response was invalid.")

        raise HTTPException(status_code=502,detail="The AI returned an invalid answer.",) from exc
    except RuntimeError as exc:
        logger.exception("Conversation question-answering failed.")
        raise HTTPException(status_code=502,detail="The AI could not answer the question. Please try again.",) from exc
    except Exception as exc:
        logger.exception("Unexpected question-answering error.")
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred while answering.",
        ) from exc
