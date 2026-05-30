from startup_cofounder.prompts import PITCH_PROMPT
from startup_cofounder.schemas import (
    BusinessModel,
    CompetitorScan,
    FinancialPlan,
    MarketSize,
    RiskRegister,
    StartupStrategy,
)
from shared.logger import Logger
from shared.structured import generate_text


class PitchDeckAgent:

    def __init__(self, model: str = "gemini-2.5-flash"):
        self.model = model
        self.log = Logger.get("startup.pitch")

    def run(
        self,
        idea: str,
        strategy: StartupStrategy,
        market: MarketSize,
        competitors: CompetitorScan,
        business_model: BusinessModel,
        financials: FinancialPlan,
        risks: RiskRegister,
    ) -> str:
        self.log.info("Composing pitch deck")
        prompt = (
            f"Idea: {idea}\n\n"
            f"Strategy:\n{strategy.model_dump_json(indent=2)}\n\n"
            f"Market:\n{market.model_dump_json(indent=2)}\n\n"
            f"Competitors:\n{competitors.model_dump_json(indent=2)}\n\n"
            f"Business model:\n{business_model.model_dump_json(indent=2)}\n\n"
            f"Financials:\n{financials.model_dump_json(indent=2)}\n\n"
            f"Risks:\n{risks.model_dump_json(indent=2)}\n\n"
            "Produce the 10-slide pitch deck."
        )
        return generate_text(
            prompt=prompt,
            model=self.model,
            system_instruction=PITCH_PROMPT,
            temperature=0.5,
            max_output_tokens=2048,
        )
