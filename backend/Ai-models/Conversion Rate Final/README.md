# Lead Conversion Prediction API

FastAPI service that calculates an explainable lead-conversion score using a flat request containing exactly ten fields. The model uses a deterministic rule-based scorer and does not require an LLM or conversation transcript.

## Input contract: `POST /predict`

The request must contain these ten fields at the top level:

| Field | Type | Notes |
|---|---|---|
| `lead_id` | string | Required, non-empty CRM lead ID |
| `client_budget` | number or `null` | Required key; use `null` if the budget is not known |
| `industry_type` | string | Required industry name |
| `meeting_count` | integer | Required; 0 or greater |
| `sales_stage` | string | Required; e.g. `new`, `qualified`, `proposal`, `negotiation`, `closed_won`, `closed_lost` |
| `priority` | string | Required; e.g. `low`, `medium`, `high`, `hot` |
| `client_pain_points` | string | Required; use an empty string if unavailable |
| `motive_summary` | string | Required; use an empty string if unavailable |
| `recommended_actions` | string | Required; supplied recommendation returned as `recommended_next_action`; use empty string to let the rules generate one |
| `reminder_status` | string | Required; e.g. `pending`, `scheduled`, `completed`, `overdue`, `missed` |

Unknown fields are rejected. Nested objects such as `conversation_analysis`, `follow_up_data`, and `conversation_history` are not part of this API contract.

### Example request

```json
{
  "lead_id": "LEAD_001",
  "client_budget": 50000,
  "industry_type": "Real Estate",
  "meeting_count": 3,
  "sales_stage": "Negotiation",
  "priority": "High",
  "client_pain_points": "Difficulty in managing customer leads",
  "motive_summary": "Looking for an automated CRM solution",
  "recommended_actions": "Schedule a product demo and share pricing details",
  "reminder_status": "Pending"
}
```

## Scoring behaviour

- Starts at a neutral score of 50.
- Uses meeting count, budget, sales stage, priority, reminder status, and need/motive text to adjust the score.
- Industry is retained as context and does not independently add or subtract points.
- `closed_won` / `won` stages return `predicted_outcome: Converted` with a null score.
- `closed_lost` / `lost` stages return `predicted_outcome: Not Converted` with a null score.
- The score is a heuristic, not a calibrated probability. Validate it against historical won/lost CRM records before business-critical use.
- If `recommended_actions` is non-empty, it is returned as `recommended_next_action`. If empty, the rules generate a suggested action.

## Response

The response includes `lead_id`, `conversion_score`, `conversion_risk`, `risk_category`, `predicted_outcome`, `crm_conversion_status`, `key_conversion_factors`, `recommended_next_action`, `analysis_mode`, `llm_status`, model version/type, and a confidence note.

## Setup (PowerShell)

```powershell
python -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Run

```powershell
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

Open `http://127.0.0.1:8000/docs` for Swagger UI.

## Test

```powershell
pip install -r requirements-dev.txt
pytest -v
```

## Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Service health |
| GET | `/model-info` | Model version and score thresholds |
| POST | `/predict` | Calculate lead conversion score |
| GET | `/docs` | Swagger UI |
| GET | `/redoc` | ReDoc |
