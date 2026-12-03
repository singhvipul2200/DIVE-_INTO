# AI Smart Lead Generation API

## 1. Overview

AI Smart Lead Generation is a Python-based REST API built using FastAPI. It searches for business leads using SerpAPI and removes duplicate records before returning the results.

The API accepts a location, industry, requested number of leads, and existing lead records. It returns unique leads along with a summary of the search and deduplication results.

## 2. Features

- Business lead generation using SerpAPI.
- Search based on location and industry.
- Configurable number of requested leads.
- Duplicate detection against existing leads supplied in the request.
- Structured JSON API responses.
- Interactive API documentation using Swagger UI.
- Health-check endpoints for service status.

## 3. Project Structure

```text
Lead Generation/
├── api.py
├── routers/
│   └── lead_generation.py
├── src/
│   ├── lead_search_engine.py
│   ├── serpapi_service.py
│   └── deduplication.py
├── .env
├── requirements.txt
└── README.md
```

The structure may vary depending on the current repository. Keep all imports consistent with the actual file locations.

## 4. Technology Stack

- **Python:** Core programming language
- **FastAPI:** REST API framework
- **Uvicorn:** ASGI server
- **Pydantic:** Request validation
- **SerpAPI:** Business search provider
- **Pandas:** DataFrame handling and lead data processing
- **python-dotenv:** Environment variable loading

## 5. Prerequisites

- Python 3.10 or newer recommended
- A valid SerpAPI API key
- Internet connection
- A virtual environment for dependency isolation

## 6. Installation and Setup

### Step 1: Create a virtual environment

Open the terminal in the project root directory.

```bash
python -m venv venv
```

### Step 2: Activate the environment

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

**Windows Command Prompt:**

```bat
venv\Scripts\activate.bat
```

### Step 3: Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Step 4: Configure the API key

Create a `.env` file in the project root.

```dotenv
SERPAPI_API_KEY=your_serpapi_api_key
```

Use the exact variable name expected by the SerpAPI service implementation. Never commit real API keys or credentials to version control.

## 7. Run the API

From the project root, run:

```bash
python -m uvicorn api:app --reload --port 8000
```

The API will be available at:

`http://127.0.0.1:8000`

## 8. API Documentation

Once the server is running:

| Resource | URL |
|---|---|
| Swagger UI | `http://127.0.0.1:8000/docs` |
| ReDoc | `http://127.0.0.1:8000/redoc` |
| Root endpoint | `http://127.0.0.1:8000/` |
| Health check | `http://127.0.0.1:8000/health` |

Swagger UI can be used to test the endpoints interactively.

## 9. Generate Leads

### Endpoint

**Method:** `POST`

**Path:** `/api/v1/leads/generate`

**Content-Type:** `application/json`

### Request body

```json
{
  "location": "Indore, Madhya Pradesh",
  "industry": "Software Companies",
  "num_leads": 10,
  "existing_leads": []
}
```

### Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `location` | String | Yes | Location to search |
| `industry` | String | Yes | Industry or business category |
| `num_leads` | Integer | Yes | Number of requested leads; allowed range is 1–100 |
| `existing_leads` | Array of objects | No | Existing lead records used for duplicate detection; defaults to an empty list |

### Response format

The endpoint returns a JSON response containing the success status, a message, summary counts, and unique lead records.

Example structure:

```json
{
  "success": true,
  "message": "Lead generation completed.",
  "summary": {
    "requested_leads": 10,
    "searched_leads": 10,
    "duplicate_count": 2,
    "new_count": 8,
    "returned_leads": 8
  },
  "data": []
}
```

The counts above are illustrative. Actual results depend on the search results and deduplication logic.

## 10. Deduplication Logic

The API passes search results and the supplied `existing_leads` to the deduplication module.

The deduplication module is responsible for identifying duplicate records and returning unique leads.

**Important:** The API can compare results with CRM records only when those records are supplied through `existing_leads`, unless a separate database integration is implemented.

The backend team should provide the existing lead records in the expected format.

## 11. Error Handling

The API uses HTTP status codes to communicate errors.

| Status code | Meaning |
|---|---|
| `200` | Request processed successfully |
| `422` | Invalid request data |
| `502` | Lead search failure |
| `500` | Deduplication or internal processing failure |

Exact error responses depend on the implementation of the endpoint.

## 12. Troubleshooting

### API fails to start

- Confirm the virtual environment is activated.
- Install dependencies from `requirements.txt`.
- Run the command from the project root.
- Verify that `api.py`, `routers/lead_generation.py`, and required modules exist.

### SerpAPI returns an error

- Verify the API key in `.env`.
- Confirm the environment variable name matches the code.
- Check internet connectivity and SerpAPI usage limits.

### No leads are returned

- Verify the requested location and industry.
- Check the terminal logs.
- Confirm the search provider returned results.

### Duplicate count is unexpectedly zero

- Check whether `existing_leads` contains CRM records.
- Verify that field names and formats match those expected by the deduplication module.

## 13. Scope and Responsibilities

This service is responsible for:

- Searching business leads.
- Deduplicating search results.
- Returning unique leads through the API.

Website Analysis, Lighthouse scoring, Network Analysis, Lead Scoring, and database persistence are outside this service's current scope unless separately integrated.

The backend team is responsible for consuming the API response and integrating it with the CRM database.

## 14. Security and Version Control

- Keep API keys and credentials in `.env`.
- Do not commit `.env` or the virtual environment.
- Add `venv/`, `.env`, and `__pycache__/` to `.gitignore`.
- Do not log API keys or other secrets.
