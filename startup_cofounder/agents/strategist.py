import json

from startup_cofounder.prompts import STRATEGIST_PROMPT
from startup_cofounder.schemas import StartupStrategy
from startup_cofounder.synth.generate import load_priors
from shared.logger import Logger
from shared.structured import generate_structured


class StrategistAgent:

    def __init__(self, model: str = "gemini-2.5-flash"):
        self.model = model
        self.log = Logger.get("startup.strategist")

    def run(self, idea: str) -> StartupStrategy:
        self.log.info("Shaping strategy for idea")
        priors = load_priors()
        prompt = (
            f"Idea: {idea}\n\n"
            f"Industry priors (optional reference):\n{json.dumps(priors, indent=2)}\n\n"
            "Articulate vision, target customer, value proposition, GTM."
        )
        return generate_structured(
            prompt=prompt,
            schema=StartupStrategy,
            model=self.model,
            system_instruction=STRATEGIST_PROMPT,
            temperature=0.5,
        )
