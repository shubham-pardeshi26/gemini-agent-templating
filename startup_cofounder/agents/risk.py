from startup_cofounder.prompts import RISK_PROMPT
from startup_cofounder.schemas import (
    CompetitorScan,
    MarketSize,
    RiskRegister,
    StartupStrategy,
)
from shared.logger import Logger
from shared.structured import generate_structured


class RiskAgent:

    def __init__(self, model: str = "gemini-2.5-flash"):
        self.model = model
        self.log = Logger.get("startup.risk")

    def run(
        self,
        idea: str,
        strategy: StartupStrategy,
        market: MarketSize,
        competitors: CompetitorScan,
    ) -> RiskRegister:
        self.log.info("Identifying risks")
        prompt = (
            f"Idea: {idea}\n\n"
            f"Strategy:\n{strategy.model_dump_json(indent=2)}\n\n"
            f"Market:\n{market.model_dump_json(indent=2)}\n\n"
            f"Competitors:\n{competitors.model_dump_json(indent=2)}\n\n"
            "Enumerate the most material risks."
        )
        return generate_structured(
            prompt=prompt,
            schema=RiskRegister,
            model=self.model,
            system_instruction=RISK_PROMPT,
            temperature=0.3,
        )
