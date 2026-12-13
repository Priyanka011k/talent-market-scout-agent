
import json

from langgraph.types import interrupt

from services.llm_service import search_jobs_with_llm
from services.analyzer import analyze_market
from services.report_generator import generate_report


def clarify_request(state: dict) -> dict:
    """Pause execution when essential hiring details are missing."""

    role = str(state.get("role") or "").strip()
    location = str(state.get("location") or "").strip()

    questions = []

    if not role:
        questions.append("Which job role are you hiring for?")

    if not location:
        questions.append("Which location should we search in?")

    if questions:
        answers = interrupt({
            "message": "I need a little more information.",
            "questions": questions,
        })

        return {
            "role": answers.get("role", role),
            "location": answers.get("location", location),
            "clarifying_questions": questions,
            "clarification_answers": answers,
            "needs_clarification": False,
        }

    return {
        "needs_clarification": False,
        "clarifying_questions": [],
    }


def fetch_jobs(state: dict) -> dict:
    """Fetch job postings through Gemini tool calling."""

    role = state.get("role", "")
    search_location = (
        state.get("search_location") or state.get("location", "")
    )

    try:
        data = search_jobs_with_llm(
    role=role,
    location=search_location,
    seniority=state.get("seniority", "Not specified"),
    work_mode=state.get("work_mode", "Not specified"),
    max_results=100,
)

        if data.get("error"):
            return {
                "postings": [],
                "errors": [data["error"]],
            }

        return {
            "postings": data.get("jobs", []),
            "run_notes": {
                "data_source": data.get("source"),
                "data_limitations": data.get("limitations", []),
            },
        }

    except Exception as error:
        return {
            "postings": [],
            "errors": [str(error)],
        }


def broaden_search(state: dict) -> dict:
    """Broaden the search when too few postings are found."""

    return {
        "search_location": "anywhere",
        "retry_count": state.get("retry_count", 0) + 1,
    }


def analyze_jobs(state: dict) -> dict:
    """Analyze collected postings."""

    analysis = analyze_market(
        jobs=state.get("postings", []),
        role=state.get("role", ""),
        location=state.get("location", ""),
    )

    return {"analysis": analysis}


def create_report(state: dict) -> dict:
    """Generate the final validated market report."""

    report = generate_report(
        analysis=state.get("analysis", {}),
        questions_asked=state.get("clarifying_questions", []),
        answers_received=state.get("clarification_answers", {}),
        assumptions=state.get("run_notes", {}).get(
            "data_limitations", []
        ),
    )

    return {"report": report}
