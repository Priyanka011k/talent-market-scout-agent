
import re
from collections import Counter
from datetime import datetime, timedelta, timezone
from statistics import median
from typing import Any


# Standardize skill names so synonyms are counted together.
SKILL_ALIASES = {
    "javascript": ["javascript", "js"],
    "typescript": ["typescript", "ts"],
    "python": ["python"],
    "java": ["java"],
    "react": ["react", "react.js", "reactjs"],
    "node.js": ["node.js", "nodejs", "node"],
    "fastapi": ["fastapi"],
    "django": ["django"],
    "flask": ["flask"],
    "sql": ["sql", "postgresql", "mysql"],
    "mongodb": ["mongodb", "mongo"],
    "aws": ["aws", "amazon web services"],
    "docker": ["docker"],
    "kubernetes": ["kubernetes", "k8s"],
    "git": ["git", "github"],
    "machine learning": ["machine learning", "ml"],
    "langchain": ["langchain"],
    "langgraph": ["langgraph"],
    "rest api": ["rest api", "restful api"],
}


def deduplicate_jobs(jobs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Remove duplicate postings using their ID or job details."""
    unique = {}
    for job in jobs:
        key = job.get("id") or (
            job.get("title", "").lower(),
            job.get("company", "").lower(),
            job.get("location", "").lower(),
        )
        unique[key] = job
    return list(unique.values())


def parse_date(value: Any):
    """Convert supported date formats into timezone-aware datetimes."""
    if not value:
        return None

    try:
        if isinstance(value, (int, float)):
            return datetime.fromtimestamp(value, tz=timezone.utc)

        parsed = datetime.fromisoformat(
            str(value).replace("Z", "+00:00")
        )

        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)

        return parsed
    except (ValueError, TypeError, OverflowError):
        return None


def extract_skills(jobs: list[dict[str, Any]]) -> Counter:
    """Count each recognized skill at most once per posting."""
    counts = Counter()

    for job in jobs:
        text = " ".join([
            str(job.get("title", "")),
            str(job.get("description", "")),
            " ".join(job.get("skills") or []),
        ]).lower()

        for standard_name, aliases in SKILL_ALIASES.items():
            if any(
                re.search(
                    r"(?<![a-z0-9+#.])" + re.escape(alias)
                    + r"(?![a-z0-9+#.])",
                    text,
                )
                for alias in aliases
            ):
                counts[standard_name] += 1

    return counts


def analyze_salary(jobs: list[dict[str, Any]]) -> dict:
    """Calculate salary statistics without mixing currencies."""
    salary_groups = {}

    for job in jobs:
        low = job.get("salary_min")
        high = job.get("salary_max")
        currency = job.get("salary_currency")

        if low is None and high is None:
            continue

        if not currency:
            continue

        try:
            low = float(low) if low is not None else float(high)
            high = float(high) if high is not None else float(low)

            if low < 0 or high < 0 or low > high:
                continue

            salary_groups.setdefault(currency, []).append(
                (low + high) / 2
            )
        except (ValueError, TypeError):
            continue

    total = len(jobs)
    disclosed = sum(len(values) for values in salary_groups.values())

    result = {
        "postings_with_salary": disclosed,
        "postings_without_salary": total - disclosed,
        "salary_disclosure_share_percent": round(
            disclosed / total * 100, 2
        ) if total else 0,
        "by_currency": {},
        "note": (
            "Salary values are estimates based on the midpoint of "
            "each supplied salary range. Currency and pay period "
            "are not converted or assumed."
        ),
    }

    for currency, values in salary_groups.items():
        ordered = sorted(values)
        result["by_currency"][currency] = {
            "minimum": min(ordered),
            "maximum": max(ordered),
            "median": median(ordered),
            "middle_50_percent": {
                "lower": ordered[int((len(ordered) - 1) * 0.25)],
                "upper": ordered[int((len(ordered) - 1) * 0.75)],
            },
            "sample_size": len(ordered),
        }

    return result


def analyze_market(
    jobs: list[dict[str, Any]],
    role: str,
    location: str,
) -> dict:
    """Generate a structured analysis of collected job postings."""

    unique_jobs = deduplicate_jobs(jobs)
    total = len(unique_jobs)

    now = datetime.now(timezone.utc)
    cutoff = now - timedelta(days=30)

    recent = sum(
        1 for job in unique_jobs
        if (parsed := parse_date(job.get("created")))
        and parsed >= cutoff
        and parsed <= now
    )

    employers = Counter(
        job.get("company", "Unknown")
        for job in unique_jobs
        if job.get("company")
    )

    skills = extract_skills(unique_jobs)
    salary = analyze_salary(unique_jobs)

    top_employers = [
        {"company": name, "postings": count}
        for name, count in employers.most_common(10)
    ]

    top_skills = [
        {"skill": name, "postings": count}
        for name, count in skills.most_common(15)
    ]

    confidence = (
        "High" if total >= 50
        else "Medium" if total >= 15
        else "Low"
    )

    insights = [
        {
            "insight": (
                f"Found {total} unique postings for {role} "
                f"in {location}."
            ),
            "confidence": confidence,
            "posting_count": total,
        },
        {
            "insight": (
                f"{recent} postings were created in the last 30 days."
            ),
            "confidence": confidence if total else "Low",
            "posting_count": total,
        },
    ]

    if top_skills:
        top = top_skills[0]
        insights.append({
            "insight": (
                f"{top['skill']} is the most frequently detected "
                f"skill, appearing in {top['postings']} postings."
            ),
            "confidence": confidence,
            "posting_count": total,
        })

    return {
        "role": role,
        "location": location,
        "total_postings": total,
        "recent_postings": recent,
        "top_employers": top_employers,
        "salary_analysis": salary,
        "top_skills": top_skills,
        "insights": insights,
        "data_source": "Arbeitnow",
        "data_limitations": [
            "Coverage is primarily Europe and UK.",
            "Results depend on the API feed and keyword matching.",
            "Salary analysis is unavailable when salary data is missing.",
        ],
    }
