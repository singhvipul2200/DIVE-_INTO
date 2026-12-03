# AI Smart Lead Generation & Lead Scoring
# 1. Project Overview

AI Smart Lead Generation is a Python-based project designed to discover business leads using search criteria such as location and industry. It retrieves business information using SerpAPI, processes the results, and supports duplicate detection using existing lead records.

The project also includes website analysis and lead scoring functionality intended to evaluate website quality using Google Lighthouse. Network analysis is handled separately from Lighthouse-based lead scoring.

The APIs are built using FastAPI, which provides REST endpoints and automatically generated interactive API documentation through Swagger UI.

# Project Objectives

  # Generate business leads based on location and industry.

  # Retrieve and clean business information.

  # Identify duplicate leads using supplied existing records.

  # Analyze website quality using Lighthouse.

  # Calculate lead scores and assign priorities using the implemented scoring rules.

# Collect network-analysis metrics separately.

# Provide APIs for integration with the CRM backend.

# 2. Key Features

   # Lead Generation

Search businesses based on location and industry.

Configure the requested number of leads.

Retrieve business information through SerpAPI.

Process and normalize search results.

  # Deduplication

Compare generated leads with existing lead records supplied in the request.

Avoid returning matching records where the configured deduplication logic identifies them.

Support integration with historical lead records retrieved by the backend.

  # Website Analysis

Analyze websites using Google Lighthouse, where supported by the active implementation.

Extract configured website audit information.

Handle website-analysis failures and inaccessible websites.

  # Lead Scoring

Calculate lead scores using the implemented Lighthouse-based scoring logic.

Assign lead priorities according to the configured thresholds.

Keep network-analysis metrics separate from the Lighthouse lead score.

  # API Documentation

Use FastAPI to expose endpoints.

Test endpoints through Swagger UI.

Provide JSON request and response formats for backend integration.

# 3. Technology Stack

Technology

Python
FastAPI
Uvicorn
SerpAPI
BeautifulSoup
Requests
Google Lighthouse
Playwright / Selenium
Pandas / NumPy
Python dotenv

The exact dependencies should be confirmed against the current requirements.txt and source-code imports.

# 4. Project Structure

The following structure describes the modules discussed during development. Confirm the actual repository before assuming every listed file exists.

AI-Smart-Lead-Generation/
│
├── app.py
├── api.py
├── config.py
├── requirements.txt
├── .env
├── .env.example
├── README.md
│
├── routers/
│   ├── lead_generation.py
│   └── lead_score.py
│
└── src/
    ├── input_handler.py
    ├── lead_search_engine.py
    ├── serpapi_service.py
    ├── deduplication.py
    ├── email_fetcher.py
    ├── website_analyzer.py
    ├── website_lighthouse_analyzer.py
    ├── website_network_analyzer.py
    ├── lead_score.py
    └── export_service.py

File Responsibilities

File                                                       Description

app.py                              Application entry point, if used by the current branch.

api.py                              May define the FastAPI application and register routes.

config.py                           Centralized configuration, if implemented.

routers/lead_generation.py           Handles lead-generation API requests and responses.

routers/lead_score.py               Handles lead-scoring or analysis routes, if registered.

src/input_handler.py                Validates or normalizes input, if called by the workflow.

src/lead_search_engine.py            Coordinates the lead-search process.

src/serpapi_service.py                Communicates with SerpAPI.

src/deduplication.py               Compares incoming leads against supplied existing records.

src/email_fetcher.py                   Contains email-discovery logic, if integrated.

src/website_analyzer.py           Coordinates website analysis, if used.

src/website_lighthouse_analyzer.py      Performs Lighthouse-related analysis, if used.

src/website_network_analyzer.py          Collects network-analysis metrics, if used.

src/lead_score.py                    Calculates lead scores and priorities.

src/export_service.py                Contains export helpers, if implemented and connected.

# 5. System Workflow

flowchart TD
    A[Backend or API Client] --> B[FastAPI Endpoint]
    B --> C[Validate Request]
    C --> D[Search Businesses Using SerpAPI]
    D --> E[Clean and Normalize Results]
    E --> F[Compare Existing Leads]
    F --> G[Return Lead Generation Results]
    G -. Separate API call if required .-> H[Website Analysis]
    H --> I[Lighthouse Audit]
    H --> J[Network Analysis]
    I --> K[Calculate Lead Score]
    K --> L[Assign Priority]
    J --> M[Return Network Metrics Separately]

Important: Website analysis is shown as a potentially separate step. The lead-generation endpoint will populate analysis and scoring fields only if the active route calls the relevant modules and maps their outputs into the response.

# 6. Prerequisites

Install the following software before running the project:

Python compatible with the project's dependencies.

# pip.

# Node.js and npm, if Lighthouse is required.

# A valid SerpAPI API key.

# Google Chrome or Chromium, if required by the configured analysis tools.

# Git, if cloning the repository.

# 7. Installation and Setup

The commands below are for Windows PowerShell.

Step 1: Open the project directory

# cd "E:\All_AI_Models\AI Smart Lead Generation-upto Lead Score seperately"

Replace this path with the actual project location.

Step 2: Create a virtual environment

# python -m venv venv

Step 3: Activate the virtual environment

# .\venv\Scripts\Activate.ps1

Step 4: Upgrade pip

# python -m pip install --upgrade pip

Step 5: Install dependencies

# pip install -r requirements.txt

If the project uses Playwright, install Chromium:

# playwright install chromium

Step 6: Install Lighthouse if required

Verify Node.js and npm:

# node --version
# npm --version

Install Lighthouse:

# npm install -g lighthouse

Verify the installation:

# lighthouse --version

If the project uses a configured Lighthouse executable path, verify that path in the source code or configuration.

# 8. Environment Variables

Create a .env file in the location expected by the application.

Example:

# SERPAPI_API_KEY=your_serpapi_api_key

Use the exact environment-variable name referenced in the source code. If the application expects a different name, update the example accordingly.

Security Guidelines

Never commit real API keys to GitHub.

Add .env to .gitignore.

Provide an .env.example containing placeholder values.

Do not expose API keys in logs or API responses.

Store production secrets in the deployment environment or a secrets manager.

# 9. Running the FastAPI Application

First, identify which file defines the FastAPI object named app.

If it is defined in api.py, run:

uvicorn api:app --reload

If it is defined in app.py, run:

uvicorn app:app --reload

The general format is:

uvicorn MODULE_NAME:FASTAPI_VARIABLE --reload

For example, uvicorn api:app --reload loads the app object from api.py.

Use the command that matches the actual project code.

Available Documentation URLs

When the application runs locally on the default port:

Swagger UI: http://127.0.0.1:8000/docs

ReDoc: http://127.0.0.1:8000/redoc

OpenAPI JSON: http://127.0.0.1:8000/openapi.json

These URLs are available only while the server is running at that address and port.

# 10. API Documentation and Testing

FastAPI generates Swagger documentation from the registered endpoints and request/response models.

Testing an Endpoint in Swagger

Start the FastAPI application.

Open http://127.0.0.1:8000/docs.

Find the required endpoint.

Expand the endpoint.

Click Try it out.

Enter the JSON request matching the displayed schema.

Click Execute.

Check the HTTP status code and response body.

Review the terminal logs if an error occurs.

Lead Generation Endpoint

A route used during development testing was:

/api/v2/leads/generate

The repository may use a different route prefix or version. Verify the exact path in Swagger before integrating the API with the CRM backend.

# 11. API Request Examples

Lead Generation Request

Use this example if the current endpoint supports these fields:

{
  "location": "Indore",
  "industry": "IT Services",
  "num_leads": 5,
  "existing_leads": []
}

Request Parameters

Parameter

Description

location

Location where businesses should be searched.

industry

Industry or business category to search for.

num_leads

Requested number of leads.

existing_leads

Existing lead records supplied for duplicate comparison.

Note: The request must match the actual Pydantic model shown in Swagger. Field names and required values may differ between code versions.

Website Analysis Request

If the active website-analysis endpoint accepts a list of leads in this format, a sample request could be:

{
  "leads": [
    {
      "Lead Name": "Example Business",
      "Website": "https://example.com/"
    }
  ]
}

Confirm the actual endpoint path and schema before using this example.

# 12. Deduplication Logic

Deduplication compares generated leads with existing lead records supplied to the model.

The implementation discussed during development compared normalized lead/company names and locations. Verify src/deduplication.py to confirm the exact matching rules in the current branch.

Important Considerations

The existing_leads field must contain historical records if they are to be considered during comparison.

An empty list means that no existing records were supplied for that request.

Differences in company spelling or location formatting can cause duplicates to be missed.

Passing existing records does not mean the Python service automatically queries MongoDB.

The backend should retrieve the required historical records and pass them to the API, according to the agreed request schema.

# 13. Website Analysis

Website analysis is intended to collect information about a lead's website using the tools configured in the project.

Lighthouse Analysis

Lighthouse can provide audits across categories such as:

Performance.

Accessibility.

Best practices.

SEO.

The actual categories, audits and fields returned depend on the analyzer configuration.

Network Analysis

The network-analysis module may collect metrics such as:

Total requests.

Successful requests.

Redirects.

Client errors.

Server errors.

Slow requests.

Large resources.

These metrics should remain separate from the Lighthouse lead score under the agreed model design.

Handling Website Errors

Some websites may block automated analysis or fail to produce a valid Lighthouse report.

For example, an HTTP 403 Forbidden response generally means the target website or its security layer refused the request. It does not automatically mean Lighthouse itself is broken.

The analyzer should log the failure clearly and distinguish between:

A successful audit.

A blocked website.

An invalid URL.

A timeout.

A missing or invalid Lighthouse report.

Do not treat missing audit data as proof that the website has no issues.

# 14. Lead Scoring

The lead-scoring module calculates a score and assigns a priority based on its implemented rules.

The previously discussed approach used Lighthouse issue severity and issue count. However, the final formula and the handling of missing or invalid websites need to be confirmed against the current src/lead_score.py.

Before Finalizing the Scoring Documentation

Verify:

The exact scoring formula.

The weight assigned to each scoring component.

The maximum and minimum score.

The priority thresholds for Hot, Warm and Cold.

How websites with no audit issues are handled.

How invalid, missing or blocked websites are handled.

Whether network-analysis metrics are excluded from the score.

The current source code should be treated as the source of truth for the final scoring formula.

# 15. Backend Integration

The Python model APIs and CRM backend have separate responsibilities.

Python / AI Model Team

Develop and maintain model functionality.

Expose the required FastAPI endpoints.

Define and validate request/response schemas.

Document endpoint paths and required inputs.

Handle model-level errors and return meaningful responses.

Maintain requirements.txt and API documentation.

Provide sample requests and responses for integration testing.

Backend Team

Retrieve historical lead records from MongoDB.

Pass existing records to the model where required.

Save accepted leads and analysis results in MongoDB.

Map the model response fields to the CRM schema.

Expose the saved data to the frontend.

Handle authentication, authorization, timeouts and API errors.

Suggested Integration Flow

The backend receives a lead-generation request.

The backend retrieves relevant historical leads from MongoDB.

The backend calls the Python API with the search parameters and existing leads, if supported by the schema.

The Python API returns the generated lead data.

If website analysis is a separate endpoint, the backend calls that endpoint as needed.

The backend stores the required results in MongoDB.

The frontend displays the saved lead and analysis information.

Confirm the actual endpoint contracts and response keys with the backend team before implementation.

# 16. Troubleshooting

Issue

Suggested checks

uvicorn is not recognized

Activate the virtual environment and install the project's requirements.

ModuleNotFoundError

Check the active Python environment and install the missing dependency.

Swagger does not open

Confirm that Uvicorn started successfully and that the URL and port are correct.

API returns 404

Verify the registered route and router prefix in Swagger.

SerpAPI returns no leads

Check the API key, account quota, search criteria and provider response.

Duplicate leads appear

Check existing_leads, the current matching rules and name/location normalization.

Website fields are null

Check whether the endpoint executes website analysis and maps its output into the response.

Lighthouse command fails

Check Node.js, npm, Lighthouse installation, executable path and browser setup.

Website returns 403

The website may be blocking automated requests. Log the failure and handle it as an analysis error.

Lighthouse JSON is empty or missing

Check process exit status, timeout, output path, permissions and website restrictions.

Email is missing

Check whether email enrichment is connected and whether usable contact information was found.

## Running the Project on Windows

### Step 1: Open the Project Folder

```powershell
cd "E:\All_AI_Models\AI Smart Lead Generation-upto Lead Score seperately"
```

Replace the path with your actual project directory.

### Step 2: Create a Virtual Environment

Run this command only if the virtual environment does not already exist.

```powershell
python -m venv venv
```

### Step 3: Activate the Virtual Environment

```powershell
.\venv\Scripts\Activate.ps1
```

After activation, `(venv)` should appear at the beginning of the terminal prompt.

### Step 4: Install Dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

This step is generally required for the first setup or whenever dependencies change.

### Step 5: Configure Environment Variables

Create a `.env` file in the location expected by the application and add your SerpAPI key.

```env
SERPAPI_API_KEY=your_serpapi_api_key
```

Make sure the variable name matches the one used in your Python code.

### Step 6: Run the FastAPI Application

If the FastAPI instance named `app` is defined in `api.py`, run:

```powershell
uvicorn api:app --reload
```

If it is defined in `app.py`, run:

```powershell
uvicorn app:app --reload
```

Use the command corresponding to the actual application file.

### Step 7: Open Swagger UI

Once the server starts successfully, open:

**http://127.0.0.1:8000/docs**

Use Swagger UI to test the available API endpoints.

### Step 8: Stop the Server

Press:

```text
CTRL + C
```

### Step 9: Deactivate the Virtual Environment

```powershell
deactivate
```

### Important Notes

- Activate the virtual environment whenever you open a new terminal to work on the project.
- Do not recreate the virtual environment every time.
- Run the server from the project directory.
- Keep `.env` out of GitHub.
- Verify the registered endpoint paths in Swagger before testing or integrating them with the backend.
- If the project uses Lighthouse, make sure Node.js and Lighthouse are installed and configured correctly.