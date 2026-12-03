# Conversation Intelligence AI — API Contract

Base URL for local development: `http://127.0.0.1:8000`
Swagger: `/docs` | ReDoc: `/redoc`

## Architecture and ownership

- This FastAPI service performs AI analysis, Q&A, reminder calculations, and stateless filtering only.
- The MERN backend owns MongoDB reads/writes, authentication/authorization, record IDs, and persistence.
- For `/analyze-conversation`, MERN fetches the latest five prior conversations for the same lead from MongoDB and sends them in `previous_conversations` in **oldest-first** order. After receiving the result, MERN saves the current conversation and result to MongoDB.
- For `/ask-lead`, MERN fetches up to 20 history records and sends them to Python. Python does not query MongoDB or SQLite.
- The FastAPI app does not expose `/leads`, `/leads/due-today`, or `/leads/{lead_id}/history`; those are backend-owned data endpoints.
- The desktop Windows toast is a standalone CLI feature. The HTTP API returns reminder data; it does not itself schedule OS notifications.

## 1. GET `/health`

Response 200:
```json
{"status":"ok","service":"conversation-intelligence-ai","version":"2.0.0"}
```

## 2. POST `/analyze-conversation`

Request:
```json
{
  "lead_id": "LEAD-001",
  "bde_id": "EMP-042",
  "conversation_text": "Client discussed the product and requested a pricing proposal. They asked for a follow-up next week.",
  "previous_conversations": [
    {
      "lead_id": "LEAD-001",
      "bde_id": "EMP-042",
      "conversation_text": "In the first call, the client described their requirements.",
      "analysis": {
        "sales_stage": "INTEREST",
        "priority": "MEDIUM",
        "recommended_action": "SEND_DOCUMENTATION",
        "motive_summary": "The client wants to understand product fit."
      },
      "created_at": "2026-10-01T10:00:00+05:30"
    }
  ]
}
```

`previous_conversations` is optional (defaults to `[]`) and accepts at most 5 records. Pass records oldest-first. `conversation_text` must be at least 20 characters. IDs are normalized to uppercase with separators (for example `lead001` becomes `LEAD-001`).

Response 200 includes:
- `sales_stage`, `priority`, `recommended_action`, `conversation_mode`, `motive_summary`
- `scheduled_followup_date`, `scheduled_followup_time`
- `client_pain_points`, `client_recommendations`
- `follow_up_days`, `reminder` (`status`, `days_remaining`, `reminder_message`)
- normalized `lead_id`, normalized `bde_id`, `history_used`

There is intentionally **no `conversation_id`**: the MERN backend creates/owns the MongoDB record and its identifier. Python does not save the analysis.

## 3. POST `/ask-conversation`

Request:
```json
{
  "conversation_text": "The client asked about integration, SLA guarantees and pricing.",
  "question": "What is the client's main concern?"
}
```

Response 200:
```json
{"answer":"The client is asking about integration, service guarantees, and pricing."}
```

## 4. POST `/ask-lead`

Use this when the question is about the lead's full conversation history. MERN fetches history and sends it to Python.

Request:
```json
{
  "lead_id": "LEAD-001",
  "question": "What concerns has the client raised repeatedly?",
  "previous_conversations": [
    {
      "lead_id": "LEAD-001",
      "bde_id": "EMP-042",
      "conversation_text": "The client said implementation is too complex.",
      "analysis": {"client_pain_points":["Implementation is too complex"]},
      "created_at": "2026-10-01T10:00:00+05:30"
    }
  ]
}
```

Response 200: `{"answer":"..."}`. If no history is supplied, Python returns an insufficient-history answer without calling Gemini.

## 5. POST `/reminder-status`

Request:
```json
{"scheduled_followup_date":"24 Oct 2026","scheduled_followup_time":"11:00 AM"}
```

Response 200:
```json
{"status":"UPCOMING","days_remaining":9,"reminder_message":"..."}
```

Reminder status values: `OVERDUE`, `TODAY`, `TOMORROW`, `THIS_WEEK`, `UPCOMING`, `NOT_SCHEDULED`.

## 6. POST `/notifications/by-date`

MERN passes the relevant records in the request body; Python filters them without database access.

Request:
```json
{
  "date":"24 Oct 2026",
  "time":"11:00 AM",
  "entries":[
    {"client_id":"CRM-001","client_name":"David Chen","scheduled_followup_date":"24 Oct 2026","scheduled_followup_time":"11:00 AM","notes":"Pricing discussion"}
  ]
}
```

`time` is optional. Response is a list of matching entries with an added `reminder` object.

## 7. POST `/notifications/daily`

Request: `{"entries":[ ... ]}`

Returns only `OVERDUE`, `TODAY`, and `TOMORROW` entries, ordered by urgency.

## 8. POST `/notifications/client`

Request: `{"identifier":"david","entries":[ ... ]}`

Matches client name or ID (case-insensitive partial match). Returns 404 if no records match.

## Common errors

- `422`: request validation failed.
- `429`: Gemini rate limit reached; wait before retrying.
- `500`: server configuration error (for example missing `GEMINI_API_KEY`) or unexpected server error.
- `502`: Gemini service failure or invalid AI response.

Do not send the Gemini API key to the frontend or include it in requests from React. Store it only in the Python service environment.
