import json

from startup_cofounder.prompts import MARKET_RESEARCH_PROMPT
from startup_cofounder.schemas import MarketSize, StartupStrategy
from startup_cofounder.synth.generate import load_priors
from shared.logger import Logger
from shared.structured import generate_structured


class MarketResearchAgent:

    def __init__(self, model: str = "gemini-2.5-flash"):
        self.model = model
        self.log = Logger.get("startup.market")

    def run(self, idea: str, strategy: StartupStrategy) -> MarketSize:
        self.log.info("Sizing market")
        priors = load_priors()
        prompt = (
            f"Idea: {idea}\n\n"
            f"Strategy:\n{strategy.model_dump_json(indent=2)}\n\n"
            f"Industry priors (use if relevant):\n{json.dumps(priors, indent=2)}\n\n"
            "Estimate TAM/SAM/SOM with brief reasoning."
        )
        return generate_structured(
            prompt=prompt,
            schema=MarketSize,
            model=self.model,
            system_instruction=MARKET_RESEARCH_PROMPT,
            temperature=0.3,
        )
