from fastapi import APIRouter
from pydantic import BaseModel, Field

from startup_cofounder.pipeline import StartupPipeline
from startup_cofounder.synth.generate import default_data_dir, generate_all


router = APIRouter()


class StartupRequest(BaseModel):
    idea: str = Field(min_length=1)
    regenerate_synth: bool = False


@router.post("/run")
def run_startup(req: StartupRequest) -> dict:
    if req.regenerate_synth or not (default_data_dir() / "market_seed.json").exists():
        generate_all(default_data_dir())
    pipeline = StartupPipeline()
    return pipeline.run(req.idea)
