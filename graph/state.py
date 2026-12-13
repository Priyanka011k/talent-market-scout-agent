
from typing import Any, TypedDict


class ScoutState(TypedDict, total=False):
    
    user_request: str
    search_location: str

   
    role: str
    location: str
    seniority: str
    work_mode: str
    currency: str

    
    needs_clarification: bool
    clarifying_questions: list[str]
    clarification_answers: dict[str, str]

   
    postings: list[dict[str, Any]]
    retry_count: int


    report: dict[str, Any]
    run_notes: dict[str, Any]
    errors: list[str]
    # Market analysis
    analysis: dict[str, Any]