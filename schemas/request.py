
from pydantic import BaseModel, Field


class HiringRequest(BaseModel):
    role: str = Field(
        default="",
        description="Job title. Leave empty if not specified."
    )

    location: str = Field(
        default="",
        description="City or country. Leave empty if not specified."
    )

    seniority: str = Field(
        default="Not specified",
        description="Junior, mid-level, senior, or other experience level."
    )

    work_mode: str = Field(
        default="Not specified",
        description="Remote, hybrid, or onsite."
    )

    currency: str = Field(
        default="Not specified",
        description="Salary currency, if mentioned."
    )
