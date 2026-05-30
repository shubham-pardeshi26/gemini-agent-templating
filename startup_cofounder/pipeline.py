"""StartupPipeline orchestrates 7 agents end-to-end."""

from __future__ import annotations

from typing import Any

from startup_cofounder.agents.business_model import BusinessModelAgent
from startup_cofounder.agents.competitor import CompetitorAgent
from startup_cofounder.agents.financial import FinancialAgent
from startup_cofounder.agents.market_research import MarketResearchAgent
from startup_cofounder.agents.pitch_deck import PitchDeckAgent
from startup_cofounder.agents.risk import RiskAgent
from startup_cofounder.agents.strategist import StrategistAgent
from shared.logger import Logger


class StartupPipeline:

    def __init__(self) -> None:
        self.log = Logger.get("startup.pipeline")
        self.strategist = StrategistAgent()
        self.market = MarketResearchAgent()
        self.competitor = CompetitorAgent()
        self.business_model = BusinessModelAgent()
        self.financial = FinancialAgent()
        self.risk = RiskAgent()
        self.pitch = PitchDeckAgent()

    def run(self, idea: str) -> dict[str, Any]:
        self.log.info("Pipeline start | idea=%r", idea[:80])

        strategy = self.strategist.run(idea)
        self.log.info("Strategy ready")

        market = self.market.run(idea, strategy)
        self.log.info("Market sized | TAM=%s", market.tam_usd)

        competitors = self.competitor.run(idea, strategy)
        self.log.info("Competitors scanned | %d", len(competitors.competitors))

        business_model = self.business_model.run(idea, strategy, market)
        self.log.info(
            "Business model designed | %d tiers, %d revenue streams",
            len(business_model.pricing_tiers),
            len(business_model.revenue_streams),
        )

        financials = self.financial.run(idea, strategy, market, business_model)
        self.log.info("Financials done | %d years", len(financials.forecast))

        risks = self.risk.run(idea, strategy, market, competitors)
        self.log.info("Risks identified | %d", len(risks.risks))

        pitch_md = self.pitch.run(
            idea, strategy, market, competitors, business_model, financials, risks
        )
        self.log.info("Pitch deck done | %d chars", len(pitch_md))

        return {
            "strategy": strategy.model_dump(),
            "market": market.model_dump(),
            "competitors": competitors.model_dump(),
            "business_model": business_model.model_dump(),
            "financials": financials.model_dump(),
            "risks": risks.model_dump(),
            "pitch": pitch_md,
        }
