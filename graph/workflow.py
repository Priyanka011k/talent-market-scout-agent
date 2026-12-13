
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver

from graph.state import ScoutState
from graph.nodes import (
    clarify_request,
    fetch_jobs,
    analyze_jobs,
    create_report,
    broaden_search,
)


def check_posting_count(state: dict) -> str:
    """Decide whether another search is needed."""

    postings = state.get("postings", [])
    retry_count = state.get("retry_count", 0)
    search_location = state.get("search_location") or state.get("location")

    if (
        len(postings) < 5
        and retry_count < 2
        and search_location != "anywhere"
    ):
        return "broaden"

    return "analyze"


def build_workflow():
    """Build and compile the Talent Market Scout graph."""

    builder = StateGraph(ScoutState)

    builder.add_node("clarify_request", clarify_request)
    builder.add_node("fetch_jobs", fetch_jobs)
    builder.add_node("broaden_search", broaden_search)
    builder.add_node("analyze_jobs", analyze_jobs)
    builder.add_node("create_report", create_report)

    builder.add_edge(START, "clarify_request")
    builder.add_edge("clarify_request", "fetch_jobs")

    builder.add_conditional_edges(
        "fetch_jobs",
        check_posting_count,
        {
            "broaden": "broaden_search",
            "analyze": "analyze_jobs",
        },
    )

    builder.add_edge("broaden_search", "fetch_jobs")
    builder.add_edge("analyze_jobs", "create_report")
    builder.add_edge("create_report", END)

    checkpointer = MemorySaver()

    return builder.compile(checkpointer=checkpointer)


scout_graph = build_workflow()
