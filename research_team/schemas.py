"""Schemas for research_team structured outputs."""

from __future__ import annotations

from pydantic import BaseModel, Field


class ResearchPlan(BaseModel):
    objective: str
    sub_questions: list[str]


class SearchHit(BaseModel):
    sub_question: str
    answer: str
    citations: list[str] = Field(default_factory=list)


class Claim(BaseModel):
    text: str
    sources: list[str] = Field(default_factory=list)


class FactCheckResult(BaseModel):
    claim: str
    verdict: str = Field(description="supported | contested | unsupported")
    rationale: str


class FactCheckReport(BaseModel):
    results: list[FactCheckResult]


class ResearchInsights(BaseModel):
    key_insights: list[str]
    trends: list[str]
    opportunities: list[str]
    risks: list[str]
