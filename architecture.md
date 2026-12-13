# Talent Market Scout Agent — Architecture

## 1. Overview

Talent Market Scout Agent is a stateful AI-powered research workflow designed to help recruiters understand hiring-market trends using real job-posting data.

The system accepts natural-language hiring requirements, identifies missing information, retrieves relevant job postings, analyzes the collected dataset, and generates validated JSON and Markdown reports.

## 2. Architecture Components

| Component | Responsibility |
|---|---|
| `main.py` | Accepts user input, starts the workflow, handles clarification responses, and saves reports. |
| `services/llm_service.py` | Integrates Gemini for structured requirement extraction and tool calling. |
| `graph/state.py` | Defines the shared typed workflow state. |
| `graph/nodes.py` | Implements clarification, job fetching, analysis, and report-generation nodes. |
| `graph/workflow.py` | Defines the LangGraph state machine and conditional routing. |
| `tools/jobs_api.py` | Exposes job search as a LangChain tool and retrieves postings from Arbeitnow. |
| `services/analyzer.py` | Deduplicates postings and calculates market statistics. |
| `services/report_generator.py` | Builds and validates the final report. |
| `schemas/request.py` | Defines the structured hiring request. |
| `schemas/report.py` | Defines Pydantic report models. |

## 3. Execution Flow

**Step 1 — Requirement extraction**

Gemini converts the recruiter's natural-language request into a structured hiring request containing role, location, seniority, work mode, and currency.

**Step 2 — Human-in-the-loop clarification**

LangGraph checks whether essential fields are missing. If the role or location is unavailable, the workflow uses `interrupt()` to pause execution.

The user supplies the missing information, and `Command(resume=...)` resumes the workflow using the same thread ID and checkpointer.

**Step 3 — Job retrieval**

Gemini is provided with the LangChain `search_jobs` tool using model-bound tool calling.

The tool retrieves real postings from the Arbeitnow public API and filters them according to the hiring requirements.

**Step 4 — Data processing**

The analyzer:
- Removes duplicate postings.
- Processes posting dates.
- Extracts skills and merges supported synonyms.
- Identifies frequently occurring skills and employers.
- Calculates salary statistics where salary data is available.

**Step 5 — Report generation**

The report generator creates a Pydantic-validated report containing market statistics, insights, recommendations, hiring outlook, and run notes.

**Step 6 — Output**

The final report is saved in JSON and Markdown formats.

## 4. State Management

The LangGraph state stores:

- Original user request
- Extracted hiring requirements
- Clarification questions and answers
- Collected job postings
- Retry count and search location
- Analysis results
- Final report
- Errors and execution notes

A checkpointer preserves the workflow state during human-in-the-loop interruption and resumption.

## 5. Error Handling and Limitations

The implementation handles API request failures, timeouts, invalid responses, missing salary information, and small result sets.

Search results are constrained by the source API's geographic coverage and available fields. The report communicates these limitations and uses confidence levels to avoid overstating conclusions.

## 6. Design Principles

- Modular architecture with separate responsibilities.
- Typed shared state and structured Pydantic models.
- Human-in-the-loop interaction for incomplete requests.
- Real job-posting data instead of fabricated examples.
- Transparent assumptions and confidence levels.
- Reproducible clear and ambiguous sample runs.

## 7. Future Scope

Potential improvements include additional job-board integrations, stronger search expansion, salary normalization, automated testing, and a Streamlit dashboard.