
from typing import Literal
from pydantic import BaseModel, Field


class MarketInsight(BaseModel):
    insight: str
    confidence: Literal["High", "Medium", "Low"]
    posting_count: int = Field(ge=0)


class HiringRecommendation(BaseModel):
    suggested_title: str
    salary_range: str
    required_skills: list[str]


class HiringOutlook(BaseModel):
    status: Literal["Favourable", "Competitive", "Hard to fill"]
    reason: str


class RunNotes(BaseModel):
    questions_asked: list[str] = []
    answers_received: dict[str, str] = {}
    postings_analyzed: int = 0
    assumptions: list[str] = []


class MarketReport(BaseModel):
    role: str
    location: str
    summary: str

    total_postings: int
    recent_postings: int

    top_employers: list[str]

    salary_analysis: dict = Field(default_factory=dict)

    top_skills: list[str]

    insights: list[MarketInsight]

    recommendations: list[HiringRecommendation]

    hiring_outlook: HiringOutlook

    run_notes: RunNotes
