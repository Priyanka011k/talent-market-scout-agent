# Talent Market Scout Agent

An AI-powered hiring market research agent that analyzes real job postings based on a hiring requirement and generates a structured talent market report.

## Features

- Accepts natural-language hiring requirements.
- Extracts role, location, seniority, work mode, and currency using Gemini.
- Uses human-in-the-loop clarification when essential information is missing.
- Searches real job postings through the Arbeitnow public Job Board API.
- Uses LangChain tool calling to invoke the job-search tool.
- Removes duplicate postings.
- Analyzes job demand, recent postings, employers, skills, and available salary information.
- Generates validated reports using Pydantic.
- Exports reports in JSON and Markdown formats.
- Includes clear-request and ambiguous-request sample runs.

## Tech Stack

- Python
- LangGraph
- LangChain
- Google Gemini
- Pydantic
- Requests
- Arbeitnow Job Board API

## Project Structure

```text
talent-market-scout-agent/
├── graph/
│   ├── state.py
│   ├── nodes.py
│   └── workflow.py
├── tools/
│   └── jobs_api.py
├── schemas/
│   ├── request.py
│   └── report.py
├── services/
│   ├── analyzer.py
│   ├── llm_service.py
│   └── report_generator.py
├── samples/
│   ├── clear_run.json
│   ├── clear_run.md
│   ├── ambiguous_run.json
│   └── ambiguous_run.md
├── docs/
│   └── architecture.md
├── main.py
├── requirements.txt
├── .env.example
└── .gitignore
```

## Setup and Installation

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd talent-market-scout-agent
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy `.env.example` to `.env` and add your Gemini API key:

```env
GOOGLE_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
```

Never commit your actual `.env` file or API key.

### 5. Run the application

```bash
python main.py
```

## Example Requests

Clear request:

```text
Find senior Python developers in Berlin for remote work
```

Ambiguous request:

```text
Find Python developers
```

For an ambiguous request, the agent asks for the missing location and resumes the workflow after receiving the user's answer.

## Workflow

1. Parse the natural-language hiring requirement.
2. Check whether role and location are available.
3. Pause for clarification when required.
4. Call the job-search tool through the LLM tool-calling flow.
5. Fetch and deduplicate job postings.
6. Broaden the search when the initial result count is too low.
7. Analyze the collected postings.
8. Generate a Pydantic-validated market report.
9. Save the report as JSON and Markdown.

## Sample Outputs

The `samples/` directory contains:

- `clear_run.json` and `clear_run.md`: a request with role, location, seniority, and work mode specified.
- `ambiguous_run.json` and `ambiguous_run.md`: a request that requires human clarification.

## Data Source and Limitations

This project uses the public Arbeitnow Job Board API.

Important limitations:

- The API primarily provides European job-market coverage and may not represent other regions reliably.
- Salary information is not consistently available in collected postings.
- Seniority and work-mode filters depend on information available in job titles, descriptions, and API fields.
- The current implementation collects only the first three API pages.
- Market outlook classifications are cautious, dataset-based assessments and should not be treated as definitive labor-market predictions.

The report communicates data limitations and confidence levels to avoid presenting incomplete data as conclusive market evidence.

## Architecture

See [`architecture.md`](architecture.md) for the system architecture, LangGraph workflow, state management, and design decisions.

## Future Improvements

- Integrate additional job-board APIs.
- Improve search expansion and pagination.
- Normalize salary ranges across currencies and pay periods.
- Add automated tests.
- Build an interactive Streamlit dashboard.
