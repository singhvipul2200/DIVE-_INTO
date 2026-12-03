Conversation Intelligence AI
FastAPI service for AI-powered sales conversation analysis and conversation question answering (QA). The service uses the Gemini API to process conversation text supplied in each request.

# 1. Scope and responsibilities
This Python service provides three endpoints:
- GET /health — confirms that the API is running.
- POST /analyze-conversation — analyzes one supplied sales conversation.
- POST /ask-conversation — answers a question using the supplied conversation text.
The following responsibilities belong to the MERN backend and are not performed by this AI service:
- Reading from or writing to MongoDB.
- Fetching lead or conversation history from the database.
- Saving analysis results.
- Scheduling follow-ups, sending reminders, and managing notifications.
- Sending browser or desktop notifications.
The MERN backend should retrieve the relevant conversation, call the appropriate Python endpoint, and save or use the returned result. The Python service does not need CRM_BACKEND_URL because it does not call the MERN API.
Implementation note: If the current ConversationAnalysisResponse schema still requires follow_up_days or reminder, the analysis endpoint may still return those fields. To remove reminder calculations completely, update main.py and schemas/conversation_analysis.py together before deleting any helper modules. Extracted scheduled_followup_date and scheduled_followup_time can remain as analysis data if the MERN backend needs them; extracting a date/time does not schedule a reminder.

# 2. Integration architecture
React frontend
      |
      v
MERN backend  <------>  MongoDB
      |
      | HTTP request with conversation text
      v
FastAPI Conversation Intelligence AI
      |
      | Gemini API request (server-side)
      v
Gemini API
Request flow
1. The user interacts with the React frontend.
2. The MERN backend retrieves the conversation and any required CRM records from MongoDB.
3. The MERN backend sends the conversation text to the relevant FastAPI endpoint.
4. FastAPI validates the request and calls the AI service.
5. FastAPI returns JSON to the MERN backend.
6. The MERN backend validates and stores the result as needed, then returns suitable data to the frontend.
Keep GEMINI_API_KEY on the Python server. Do not expose it in React or send it to the browser.
# 3. Project structure
The exact files can differ by repository, but the active API code is expected to follow this structure:
conversation_ai_final/
├── main.py
├── requirements.txt
├── README.md
├── API.md                    # Optional: detailed API reference
├── .env                      # Local secrets; do not commit
├── .env.example              # Safe configuration template
├── prompts/
│   ├── __init__.py
│   ├── analysis_prompt.py    # Instructions for conversation analysis
│   └── qa_prompt.py          # Instructions for conversation Q&A
├── schemas/
│   ├── __init__.py
│   └── conversation_analysis.py
├── services/
│   ├── __init__.py
│   ├── llm_client.py         # Gemini client and AI functions
│   └── utils.py              # Input/identifier helpers
└── tests/
    └── ...                   # API and service tests
Main files
File	Purpose
main.py	FastAPI application, request validation, error handling, and API routes.
services/llm_client.py	Calls Gemini for analysis and question answering.
prompts/analysis_prompt.py	Defines the analysis instructions and expected analysis content.
prompts/qa_prompt.py	Defines how questions are answered from conversation text.
schemas/conversation_analysis.py	Defines and validates the conversation-analysis response.
services/utils.py	Shared normalization or input utility functions.
requirements.txt	Python dependencies required to run the service.
.env.example	Example environment configuration with no real secrets.


Only remove a helper or schema after checking that no active import, function, test, or response model still uses it. For example, the reminder helper modules cannot be safely deleted while main.py or the response schema still imports or requires their output.

# 4. Prerequisites
- Python 3.10 or newer (use the version supported by the repository and dependencies).
- A valid Gemini API key for live AI requests.
- Internet access from the Python service to reach Gemini.
- MERN backend and frontend only if testing the complete CRM integration. The FastAPI service can be tested independently through Swagger UI.

# 5. Setup on Windows PowerShell
Run these commands from the directory that contains main.py:
cd path\to\conversation_ai_final
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
If PowerShell blocks activation, use an approved local execution-policy option or activate the environment using the terminal supported by your team. Do not change machine-wide security settings without permission.
Open .env and add your actual Gemini API key. Example configuration:
GEMINI_API_KEY=replace_with_your_actual_key
GEMINI_MODEL=gemini-2.5-flash-lite
TIMEZONE=Asia/Kolkata
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
LOG_LEVEL=INFO
Use the model name supported by the current services/llm_client.py implementation and your Gemini account. If a variable is not read by the code, setting it in .env will not change the behavior.
Security: Never commit .env, paste a real key into README files, or expose the key in frontend code. Commit .env.example with placeholders only. If a real key has been exposed, revoke/rotate it.

# 6. Start the API
From the project directory with the virtual environment activated:
uvicorn main:app --reload --host 127.0.0.1 --port 8000
- Local API base URL: http://127.0.0.1:8000
- Interactive Swagger documentation: http://127.0.0.1:8000/docs
- Alternative ReDoc documentation: http://127.0.0.1:8000/redoc
- Health check: http://127.0.0.1:8000/health
--reload is intended for local development, not production. For deployment, run behind the infrastructure and process manager approved by your team, configure secrets through the deployment environment, and restrict network access as appropriate.
# 7. API reference
Endpoint summary
Method	Endpoint	Purpose	AI call
GET	/health	Check service availability.	No
POST	/analyze-conversation	Analyze the conversation text included in the request.	Yes
POST	/ask-conversation	Answer a question using the conversation text included in the request.	Yes


No lead-fetching, reminder-status, or notification endpoints are part of the intended API scope.
# 7.1 GET /health
Use this endpoint for a simple service health check. It does not call Gemini.
Example response (confirm exact fields against the running application):
{
  "status": "ok",
  "service": "conversation-intelligence-ai",
  "version": "2.0.0"
}
# 7.2 POST /analyze-conversation
Analyzes the conversation text provided in the current request. It does not fetch conversation history or save data to MongoDB.
Example request
{
  "lead_id": "LEAD-001",
  "bde_id": "EMP-042",
  "conversation_text": "BDE: Good morning. We provide CRM software for lead management. Client: We currently track leads in Excel and often miss follow-ups. Please share pricing and arrange a product demo next Wednesday at 11 AM. BDE: I will share the pricing proposal and coordinate the demo."
}
Field descriptions:
Field	Type	Required	Description
lead_id	string	Yes	CRM lead identifier associated with this conversation.
bde_id	string	Yes	Business Development Executive identifier.
conversation_text	string	Yes	Conversation to analyze; current schema requires at least 20 characters.


The request model rejects unknown fields. Send only the fields defined by the API contract.
Response
The endpoint returns the ConversationAnalysisResponse schema defined in schemas/conversation_analysis.py. Depending on that schema and the current implementation, it may include fields such as:
- sales_stage
- priority
- recommended_action
- conversation_mode
- motive_summary
- scheduled_followup_date
- scheduled_followup_time
- client_pain_points
- client_recommendations
- lead_id and bde_id
Check the actual schema and Swagger response model for the authoritative list, field types, and required values. Do not assume fields that are not defined in the current schema.
Integration behavior: The MERN backend should send the conversation text, receive the JSON analysis, and persist the result if required. If the schema still contains reminder or follow_up_days, those are legacy response fields to remove from both the schema and route if reminder logic is being moved fully to MERN.
# 7.3 POST /ask-conversation
Answers a question using only the conversation text supplied in the request. This endpoint does not fetch a lead or retrieve previous conversations automatically.
Example request
{
  "conversation_text": "BDE: We provide CRM software. Client: We currently manage leads in Excel and struggle to track follow-ups. Please share pricing and arrange a demo next Wednesday at 11 AM.",
  "question": "What are the client's main problems and what do they want next?"
}
Field descriptions:
Field	Type	Required	Description
conversation_text	string	Yes	The conversation that the answer must be based on.
question	string	Yes	The question to answer; current schema requires at least 5 characters.


Example response
{
  "answer": "The client struggles to track leads and follow-ups in Excel. They want pricing details and a product demo next Wednesday at 11 AM."
}
The wording above is illustrative; actual answers depend on the supplied conversation and Gemini response. For reliable answers, send the relevant conversation content and avoid relying on context that is not included in the request.
# 8. Calling the API from the MERN backend
The following Node.js example illustrates the request pattern. Adjust the base URL, route placement, timeouts, and error handling to match your backend conventions.
const AI_BASE_URL = process.env.CONVERSATION_AI_URL || "http://127.0.0.1:8000";

export async function analyzeConversation(payload) {
  const response = await fetch(`${AI_BASE_URL}/analyze-conversation`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    const detail = await response.text();
    throw new Error(`Conversation AI failed (${response.status}): ${detail}`);
  }

  return response.json();
}

export async function askAboutConversation(payload) {
  const response = await fetch(`${AI_BASE_URL}/ask-conversation`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    const detail = await response.text();
    throw new Error(`Conversation QA failed (${response.status}): ${detail}`);
  }

  return response.json();
}
Set CONVERSATION_AI_URL in the MERN backend's environment to the reachable Python service URL. This is a separate variable owned by the Node.js backend; the Python service itself does not need CRM_BACKEND_URL when it only receives requests.
Example backend payloads
Analysis:
{
  "lead_id": "LEAD-001",
  "bde_id": "EMP-042",
  "conversation_text": "BDE: Hello. Client: Please send pricing for your CRM software."
}
QA:
{
  "conversation_text": "BDE: Hello. Client: Please send pricing for your CRM software.",
  "question": "What does the client want?"
}
The examples must comply with the live Pydantic validation rules. For analysis, the current schema requires conversation_text to be at least 20 characters.
# 9. CORS configuration
CORS_ORIGINS is a comma-separated list of browser origins allowed by FastAPI. For local development, the defaults are:
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
Replace these with the exact frontend origins used in your environment. CORS controls browser access; it is not authentication and does not secure the API by itself. In production, configure trusted origins and add the authentication/network protections required by your deployment.
# 10. Errors and troubleshooting
HTTP status	Meaning	Suggested action
200	Request succeeded.	Read the JSON response.
422	Request body failed validation.	Check required fields, field names, string lengths, and JSON format.
429	Gemini rate limit reached.	Retry after a delay and review provider quota.
500	Server configuration or unexpected error.	Check server logs and verify environment variables, especially GEMINI_API_KEY.
502	AI provider failed or returned an unusable response.	Check connectivity, provider status, logs, and prompt/response validation.


# Useful checks:
1. Confirm the virtual environment is active and dependencies installed successfully.
2. Confirm .env is in the working directory and the code loads it.
3. Confirm the API key is valid and the selected model is available to the account.
4. Use /docs to inspect the actual request schemas and test requests.
5. Check terminal logs for the underlying error; never log API keys or sensitive customer conversations.
6. If the MERN backend runs in a container, 127.0.0.1 refers to that container itself. Configure a reachable service hostname/address instead.
11. Testing
Run tests from the project root:
pytest -q
Update the test suite to match the intended three endpoints. Tests should cover valid payloads, missing/blank fields, provider errors, and unexpected provider responses. Mock Gemini calls in unit tests so routine tests do not require a live API key or consume API quota.
If older tests still expect /ask-lead, /reminder-status, /notifications/by-date, /notifications/daily, or /notifications/client, update or remove those tests when those routes are removed from the application.
12. Dependencies
Install packages from requirements.txt:
pip install -r requirements.txt
Keep requirements.txt aligned with imports in the active code and the Python version used in development and deployment. Do not retain packages only used by removed CLI, SQLite, notification, or reminder functionality unless another active module still needs them. Review the current services/llm_client.py to confirm the exact Gemini SDK package and version.
13. Production checklist
- [ ] Store GEMINI_API_KEY in the deployment secret manager/environment.
- [ ] Do not commit .env or expose secrets in frontend code.
- [ ] Configure the correct CONVERSATION_AI_URL in the MERN backend.
- [ ] Configure production CORS origins if browsers call the service directly.
- [ ] Ensure MERN handles persistence, authorization, and access control for lead data.
- [ ] Set reasonable request timeouts and handle 429/502 responses.
- [ ] Remove legacy reminder fields and calculations from both main.py and the response schema if the MERN backend fully owns follow-up scheduling.
- [ ] Run tests and verify all three intended endpoints in /docs after deployment.