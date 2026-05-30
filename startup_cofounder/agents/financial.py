from startup_cofounder.prompts import FINANCIAL_PROMPT
from startup_cofounder.schemas import (
    BusinessModel,
    FinancialPlan,
    MarketSize,
    StartupStrategy,
)
from shared.logger import Logger
from shared.structured import generate_structured


class FinancialAgent:

    def __init__(self, model: str = "gemini-2.5-flash"):
        self.model = model
        self.log = Logger.get("startup.financial")

    def run(
        self,
        idea: str,
        strategy: StartupStrategy,
        market: MarketSize,
        business_model: BusinessModel,
    ) -> FinancialPlan:
        self.log.info("Generating 3-year forecast")
        prompt = (
            f"Idea: {idea}\n\n"
            f"Strategy:\n{strategy.model_dump_json(indent=2)}\n\n"
            f"Market:\n{market.model_dump_json(indent=2)}\n\n"
            f"Business model:\n{business_model.model_dump_json(indent=2)}\n\n"
            "Produce the 3-year financial forecast and list assumptions."
        )
        return generate_structured(
            prompt=prompt,
            schema=FinancialPlan,
            model=self.model,
            system_instruction=FINANCIAL_PROMPT,
            temperature=0.3,
        )
