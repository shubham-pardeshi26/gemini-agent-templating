from fastapi import APIRouter
from pydantic import BaseModel, Field

from research_team.pipeline import ResearchPipeline


router = APIRouter()


class ResearchRequest(BaseModel):
    topic: str = Field(min_length=1)
    offline: bool = False
    max_sub_questions: int = Field(default=4, ge=1, le=8)


@router.post("/run")
def run_research(req: ResearchRequest) -> dict:
    pipeline = ResearchPipeline(offline=req.offline)
    return pipeline.run(req.topic, max_sub_questions=req.max_sub_questions)
