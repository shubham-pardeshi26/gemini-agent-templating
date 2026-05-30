"""Pydantic schemas for incident_commander structured outputs."""

from __future__ import annotations

from pydantic import BaseModel, Field


class InvestigationStep(BaseModel):
    data_source: str = Field(description="metrics | logs | deps | deploys")
    question: str


class InvestigationPlan(BaseModel):
    summary: str
    steps: list[InvestigationStep]


class MetricsFindings(BaseModel):
    affected_services: list[str]
    anomalies: list[str]
    notes: str


class LogFindings(BaseModel):
    affected_services: list[str]
    dominant_error_types: list[str]
    representative_lines: list[str]
    first_seen_timestamp: str | None = None


class DependencyFindings(BaseModel):
    degraded: list[str]
    healthy: list[str]
    notes: str


class RootCause(BaseModel):
    root_cause: str
    confidence: float = Field(ge=0.0, le=1.0)
    contributing_factors: list[str]
    suspected_change: str | None = None


class RemediationAction(BaseModel):
    title: str
    command: str
    expected_effect: str
    risk: str = Field(description="low | medium | high")


class RemediationPlan(BaseModel):
    actions: list[RemediationAction]
