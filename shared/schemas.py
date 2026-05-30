"""Cross-project Pydantic types reused by multiple pipelines."""

from typing import Optional

from pydantic import BaseModel, Field


class Citation(BaseModel):
    title: str
    uri: str
    snippet: Optional[str] = None


class Finding(BaseModel):
    summary: str
    severity: str = Field(description="low | medium | high | critical")
    evidence: list[str] = Field(default_factory=list)
