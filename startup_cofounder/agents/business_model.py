from startup_cofounder.prompts import BUSINESS_MODEL_PROMPT
from startup_cofounder.schemas import BusinessModel, MarketSize, StartupStrategy
from shared.logger import Logger
from shared.structured import generate_structured


class BusinessModelAgent:

    def __init__(self, model: str = "gemini-2.5-flash"):
        self.model = model
        self.log = Logger.get("startup.business_model")

    def run(self, idea: str, strategy: StartupStrategy, market: MarketSize) -> BusinessModel:
        self.log.info("Designing business model")
        prompt = (
            f"Idea: {idea}\n\n"
            f"Strategy:\n{strategy.model_dump_json(indent=2)}\n\n"
            f"Market size:\n{market.model_dump_json(indent=2)}\n\n"
            "Propose pricing tiers, revenue streams, and target unit economics."
        )
        return generate_structured(
            prompt=prompt,
            schema=BusinessModel,
            model=self.model,
            system_instruction=BUSINESS_MODEL_PROMPT,
            temperature=0.4,
        )
