
import json
import re
import requests
from datetime import datetime, timezone
from langchain_core.tools import tool

API_URL = "https://www.arbeitnow.com/api/job-board-api"


def clean_html(text: str) -> str:
    """Remove HTML tags from job descriptions."""
    text = re.sub(r"<[^>]+>", " ", text or "")
    return re.sub(r"\s+", " ", text).strip()



def matches_role(title: str, role: str, tags: list) -> bool:
    """Match the requested role against job titles and tags."""

    generic_words = {
        "developer", "developers",
        "engineer", "engineers",
        "software", "programmer", "programmers",
        "specialist", "specialists",
        "professional", "professionals", "job"
    }

    keywords = [
        word.lower()
        for word in re.findall(r"\b[\w+#.]+\b", role)
        if word.lower() not in generic_words
    ]

    if not keywords:
        return True

    searchable = (title + " " + " ".join(tags)).lower()

    return all(keyword in searchable for keyword in keywords)


def matches_seniority(title: str, seniority: str) -> bool:
    """Check seniority using the job title."""

    level = seniority.lower().strip()
    title = title.lower()

    if level in ("", "not specified", "any"):
        return True

    if level == "senior":
        return any(
            term in title
            for term in ["senior", "sr.", "sr "]
        )

    if level in ("junior", "entry-level", "entry level"):
        return any(
            term in title
            for term in ["junior", "jr.", "jr ", "entry level"]
        )

    if level in ("mid", "mid-level", "mid level"):
        return any(
            term in title
            for term in ["mid-level", "mid level", "intermediate"]
        )

    # Do not invent a match for unsupported seniority labels.
    return True


def matches_work_mode(job: dict, work_mode: str) -> bool:
    """Match the requested work arrangement."""

    mode = work_mode.lower().strip()

    if mode in ("", "not specified", "any"):
        return True

    is_remote = job.get("remote") is True

    title = job.get("title", "").lower()
    description = clean_html(job.get("description", "")).lower()

    is_hybrid = (
        "hybrid" in title
        or "hybrid" in description
    )

    if mode == "remote":
        return is_remote

    if mode == "hybrid":
        return is_hybrid

    if mode in ("onsite", "on-site", "office"):
        return not is_remote and not is_hybrid

    return True


@tool
def search_jobs(
    role: str,
    location: str,
    seniority: str = "Not specified",
    work_mode: str = "Not specified",
    max_results: int = 100,
) -> str:
    """
    Fetch and filter real job postings from Arbeitnow.

    Args:
        role: Target job title.
        location: Desired city or country.
        seniority: Junior, mid-level, or senior.
        work_mode: Remote, hybrid, or onsite.
        max_results: Maximum number of matching jobs.
    """

    try:
        all_jobs = []
        page = 1

        # Fetch at most 3 pages to control API usage.
        while page <= 3:
            response = requests.get(
                API_URL,
                params={"page": page},
                timeout=60,
            )
            response.raise_for_status()

            data = response.json()
            jobs = data.get("data", [])

            if not jobs:
                break

            all_jobs.extend(jobs)

            if not data.get("links", {}).get("next"):
                break

            page += 1

        location_query = location.lower().strip()
        matched_jobs = []

        for job in all_jobs:
            title = job.get("title", "")
            description = clean_html(job.get("description", ""))
            tags = job.get("tags", [])
            job_location = job.get("location", "")

            role_match = matches_role(title, role, tags)

            location_match = (
                location_query in job_location.lower()
                or location_query in ("anywhere", "all locations")
            )

            seniority_match = matches_seniority(
                title, seniority
            )

            work_mode_match = matches_work_mode(
                job, work_mode
            )

            if not all([
                role_match,
                location_match,
                seniority_match,
                work_mode_match,
            ]):
                continue

            created_at = job.get("created_at")

            matched_jobs.append({
                "id": job.get("slug", ""),
                "title": title,
                "company": job.get("company_name", "Unknown"),
                "location": job_location,
                "description": description,
                "created": (
                    datetime.fromtimestamp(
                        created_at, tz=timezone.utc
                    ).isoformat()
                    if created_at else None
                ),
                "salary_min": None,
                "salary_max": None,
                "salary_currency": None,
                "skills": tags,
                "remote": job.get("remote", False),
                "url": job.get("url", ""),
                "source": "Arbeitnow",
            })

        matched_jobs = matched_jobs[:max_results]

        return json.dumps({
            "source": "Arbeitnow",
            "geographic_coverage": "Primarily Europe and UK",
            "requested_role": role,
            "requested_location": location,
            "requested_seniority": seniority,
            "requested_work_mode": work_mode,
            "jobs_fetched": len(all_jobs),
            "jobs_matched": len(matched_jobs),
            "jobs": matched_jobs,
            "limitations": [
                "This API does not provide reliable Indian-market coverage.",
                "Salary fields are not provided in the API response.",
                "Seniority is inferred from job titles, not verified experience requirements.",
                "Remote filtering relies on the API remote flag.",
                "Only the first three API pages are collected."
            ]
        })

    except requests.exceptions.Timeout:
        return json.dumps({
            "error": "Jobs API request timed out."
        })

    except requests.exceptions.RequestException as error:
        return json.dumps({
            "error": f"Jobs API error: {error}"
        })

    except (ValueError, KeyError, TypeError) as error:
        return json.dumps({
            "error": f"Invalid API response: {error}"
        })
