import json
import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

from schemas.request import HiringRequest
from tools.jobs_api import search_jobs


load_dotenv()


def get_llm():
    """Create the Gemini chat model."""

    api_key = os.getenv("GOOGLE_API_KEY")

    if not api_key:
        raise ValueError(
            "GOOGLE_API_KEY is missing. Check your .env file."
        )

    return ChatGoogleGenerativeAI(
    model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite"),
    google_api_key=api_key,
)


def parse_hiring_request(user_request: str) -> dict:
    """Extract structured hiring requirements from natural language."""

    llm = get_llm()
    structured_llm = llm.with_structured_output(HiringRequest)

    result = structured_llm.invoke(
        f"""
        Extract hiring requirements from this request.

        Do not invent missing information.
        Use 'Not specified' when seniority, work mode,
        or currency is not mentioned.

        Hiring request: {user_request}
        """
    )

    return result.model_dump()


def get_job_search_model():
    """Bind the job-search tool to Gemini."""

    llm = get_llm()
    return llm.bind_tools([search_jobs])



def search_jobs_with_llm(
    role: str,
    location: str,
    seniority: str = "Not specified",
    work_mode: str = "Not specified",
    max_results: int = 100,
) -> dict:

    model = get_job_search_model()

    response = model.invoke(
        f"""You are a talent market research assistant.

        Search for job postings using the search_jobs tool.

        Use these exact requirements:
        Role: {role}
        Location: {location}
        Seniority: {seniority}
        Work mode: {work_mode}
        Maximum results: {max_results}

        You must call the search_jobs tool.
        Pass all requirements to the tool without changing them.
        Do not answer without searching."""
    )

    if not response.tool_calls:
        raise RuntimeError(
            "Gemini did not call the search_jobs tool."
        )

    tool_call = response.tool_calls[0]

    if tool_call["name"] != "search_jobs":
        raise RuntimeError("Unexpected tool requested by Gemini.")

    tool_result = search_jobs.invoke(tool_call["args"])

    return json.loads(tool_result)
