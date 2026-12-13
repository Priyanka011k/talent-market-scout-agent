
from schemas.report import (
    MarketReport,
    MarketInsight,
    HiringRecommendation,
    HiringOutlook,
    RunNotes,
)


def generate_report(
    analysis: dict,
    questions_asked: list[str] | None = None,
    answers_received: dict[str, str] | None = None,
    assumptions: list[str] | None = None,
) -> dict:
    """Convert market analysis into a validated Pydantic report."""

    salary_data = analysis.get("salary_analysis", {})
    salary_groups = salary_data.get("by_currency", {})

    if salary_groups:
        salary_parts = []

        for currency, values in salary_groups.items():
            salary_parts.append(
                f"{currency} {values['minimum']:,.0f} - "
                f"{values['maximum']:,.0f} "
                f"(median: {values['median']:,.0f})"
            )

        salary_range = "; ".join(salary_parts)
    else:
        salary_range = "Not available in the collected postings"

    skills = analysis.get("top_skills", [])

    skill_names = [
        item["skill"] for item in skills[:10]
    ]

    insights = [
        MarketInsight(
            insight=item["insight"],
            confidence=item["confidence"],
            posting_count=item["posting_count"],
        )
        for item in analysis.get("insights", [])
    ]

    total = analysis.get("total_postings", 0)
    recent = analysis.get("recent_postings", 0)

    
    # Conservative hiring outlook based on sample size
    # and the reliability of the collected data.

    limitations = analysis.get("data_limitations", [])

    coverage_limited = any(
        "coverage" in str(item).lower()
        or "limited" in str(item).lower()
        for item in limitations
    )

    if total < 15:
        outlook_status = "Competitive"
        outlook_reason = (
            "Insufficient posting volume to establish a reliable "
            "market-wide hiring outlook."
        )

    elif coverage_limited or total < 50:
        outlook_status = "Competitive"
        outlook_reason = (
            f"Analyzed {total} postings, but the sample size or "
            "data-source coverage is insufficient to determine "
            "whether the market is favourable or hard to fill. "
            "Recent postings indicate activity only within this dataset."
        )

    elif recent / total >= 0.5:
        outlook_status = "Favourable"
        outlook_reason = (
            "A substantial share of postings is recent in a "
            "sufficiently large dataset, suggesting active hiring. "
            "This does not independently establish candidate availability."
        )

    else:
        outlook_status = "Competitive"
        outlook_reason = (
            "The collected dataset does not provide sufficient "
            "evidence to classify the market as favourable or hard to fill."
        )


    report = MarketReport(
        role=analysis.get("role", "Not specified"),
        location=analysis.get("location", "Not specified"),
        summary=(
            f"Analyzed {total} unique job postings, including "
            f"{recent} postings from the last 30 days."
        ),
        total_postings=total,
        recent_postings=recent,
        top_employers=[
            item["company"]
            for item in analysis.get("top_employers", [])
        ],
        salary_analysis=salary_data,
        top_skills=skill_names,
        insights=insights,
        recommendations=[
            HiringRecommendation(
                suggested_title=analysis.get("role", "Software Engineer"),
                salary_range=salary_range,
                required_skills=skill_names,
            )
        ],
        hiring_outlook=HiringOutlook(
            status=outlook_status,
            reason=outlook_reason,
        ),
        run_notes=RunNotes(
            questions_asked=questions_asked or [],
            answers_received=answers_received or {},
            postings_analyzed=total,
            assumptions=assumptions or analysis.get(
                "data_limitations", []
            ),
        ),
    )

    return report.model_dump(mode="json")
