from fastapi import APIRouter
from pydantic import BaseModel, Field

from incident_commander.pipeline import IncidentPipeline
from incident_commander.synth.generate import default_data_dir, generate_all


router = APIRouter()


class IncidentRequest(BaseModel):
    alert: str = Field(min_length=1, description="Alert text")
    regenerate_synth: bool = False


@router.post("/run")
def run_incident(req: IncidentRequest) -> dict:
    if req.regenerate_synth:
        generate_all(default_data_dir())
    pipeline = IncidentPipeline()
    return pipeline.run(req.alert)
