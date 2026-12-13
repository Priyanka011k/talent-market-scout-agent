
import json
from pathlib import Path
from uuid import uuid4

from langgraph.types import Command

from graph.workflow import scout_graph
from services.llm_service import parse_hiring_request


def save_reports(report: dict):
    """Save the final report in JSON and Markdown formats."""

    samples_dir = Path("samples")
    samples_dir.mkdir(exist_ok=True)

    run_notes = report.get("run_notes", {})

    # Identify whether the run required clarification.
    sample_name = (
        "ambiguous_run"
        if run_notes.get("questions_asked")
        else "clear_run"
    )

    json_path = samples_dir / f"{sample_name}.json"
    markdown_path = samples_dir / f"{sample_name}.md"

    # Save JSON report.
    with open(json_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4, ensure_ascii=False)

    # Generate Markdown report.
    markdown = f"""# Talent Market Scout Report

## Hiring Request

- **Role:** {report.get('role', 'Not specified')}
- **Location:** {report.get('location', 'Not specified')}

## Market Summary

{report.get('summary', 'No summary available')}

## Market Statistics

- **Total postings:** {report.get('total_postings', 0)}
- **Recent postings:** {report.get('recent_postings', 0)}

## Top Employers

{chr(10).join('- ' + str(item) for item in report.get('top_employers', [])) or '- No data'}

## Top Skills

{chr(10).join('- ' + str(item) for item in report.get('top_skills', [])) or '- No data'}

## Salary Analysis

```json
{json.dumps(report.get('salary_analysis', {}), indent=2)}
```

## Market Insights

{chr(10).join(
    '- [' + item['confidence'] + '] ' + item['insight']
    + ' (Postings: ' + str(item['posting_count']) + ')'
    for item in report.get('insights', [])
) or '- No insights available'}

## Recommendations

{chr(10).join(
    '- **' + item['suggested_title'] + '** | Salary: '
    + item['salary_range'] + ' | Skills: '
    + ', '.join(item['required_skills'])
    for item in report.get('recommendations', [])
) or '- No recommendations available'}

## Hiring Outlook

**{report.get('hiring_outlook', {}).get('status', 'Not available')}**

{report.get('hiring_outlook', {}).get('reason', '')}

## Run Notes

- **Postings analyzed:** {run_notes.get('postings_analyzed', 0)}
- **Questions asked:** {json.dumps(run_notes.get('questions_asked', []))}
- **Answers received:** {json.dumps(run_notes.get('answers_received', {}))}
- **Assumptions:**

{chr(10).join('- ' + str(item) for item in run_notes.get('assumptions', [])) or '- None'}
"""

    with open(markdown_path, "w", encoding="utf-8") as file:
        file.write(markdown)

    print("\nReports saved successfully!")
    print(json_path)
    print(markdown_path)


def main():
    print("\n===== TALENT MARKET SCOUT AGENT =====\n")

    user_request = input(
        "Describe your hiring requirement: "
    ).strip()

    if not user_request:
        print("Please enter a hiring requirement.")
        return

    print("\nGemini is understanding your request...")

    try:
        requirements = parse_hiring_request(user_request)
    except Exception as error:
        print(f"Could not understand the request: {error}")
        return

    # Extract and normalize essential fields.
    role = str(requirements.get("role") or "").strip()
    location = str(requirements.get("location") or "").strip()

    if role.lower() == "not specified":
        role = ""

    if location.lower() == "not specified":
        location = ""

    print("\nExtracted requirements:")
    print(json.dumps(requirements, indent=4))

    initial_state = {
        "user_request": user_request,
        "role": role,
        "location": location,
        "seniority": requirements.get("seniority", "Not specified"),
        "work_mode": requirements.get("work_mode", "Not specified"),
        "currency": requirements.get("currency", "Not specified"),
        "search_location": location,
        "retry_count": 0,
        "clarification_answers": {},
        "clarifying_questions": [],
        "run_notes": {},
        "errors": [],
    }

    # Use a fresh thread ID for every execution.
    config = {
        "configurable": {
            "thread_id": str(uuid4())
        }
    }

    result = scout_graph.invoke(initial_state, config=config)

    # Human-in-the-loop clarification.
    if "__interrupt__" in result:
        interrupt_data = result["__interrupt__"][0].value

        print("\nClarification required:")

        for question in interrupt_data["questions"]:
            print("-", question)

        answers = {}

        if not role:
            answers["role"] = input(
                "\nPlease provide the job role: "
            ).strip()

        if not location:
            answers["location"] = input(
                "Please provide the location: "
            ).strip()

        result = scout_graph.invoke(
            Command(resume=answers),
            config=config,
        )

    report = result.get("report")

    if report:
        print("\n===== FINAL MARKET REPORT =====\n")
        print(json.dumps(report, indent=4, ensure_ascii=False))
        save_reports(report)
    else:
        print("\nNo report was generated.")
        print("Errors:", result.get("errors", []))


if __name__ == "__main__":
    main()
