import json

from startup_cofounder.prompts import COMPETITOR_PROMPT
from startup_cofounder.schemas import CompetitorScan, StartupStrategy
from startup_cofounder.synth.generate import load_priors
from shared.logger import Logger
from shared.structured import generate_structured


class CompetitorAgent:

    def __init__(self, model: str = "gemini-2.5-flash"):
        self.model = model
        self.log = Logger.get("startup.competitor")

    def run(self, idea: str, strategy: StartupStrategy) -> CompetitorScan:
        self.log.info("Scanning competitors")
        priors = load_priors()
        prompt = (
            f"Idea: {idea}\n\n"
            f"Strategy:\n{strategy.model_dump_json(indent=2)}\n\n"
            f"Industry priors (top_competitors fields are useful):\n{json.dumps(priors, indent=2)}\n\n"
            "List 3-5 plausible competitors."
        )
        return generate_structured(
            prompt=prompt,
            schema=CompetitorScan,
            model=self.model,
            system_instruction=COMPETITOR_PROMPT,
            temperature=0.3,
        )
