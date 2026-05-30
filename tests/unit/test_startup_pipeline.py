from unittest.mock import MagicMock

from startup_cofounder.pipeline import StartupPipeline
from startup_cofounder.schemas import (
    BusinessModel,
    Competitor,
    CompetitorScan,
    FinancialPlan,
    MarketSize,
    PricingTier,
    Risk,
    RiskRegister,
    StartupStrategy,
    UnitEconomics,
    YearForecast,
)


def _build_pipeline_with_mocks() -> StartupPipeline:
    p = StartupPipeline.__new__(StartupPipeline)
    p.log = MagicMock()
    p.strategist = MagicMock()
    p.market = MagicMock()
    p.competitor = MagicMock()
    p.business_model = MagicMock()
    p.financial = MagicMock()
    p.risk = MagicMock()
    p.pitch = MagicMock()
    return p


def test_pipeline_runs_each_stage(sample_idea):
    p = _build_pipeline_with_mocks()
    p.strategist.run.return_value = StartupStrategy(
        vision="v", target_customer="t", value_proposition="vp", go_to_market="gtm"
    )
    p.market.run.return_value = MarketSize(
        tam_usd="$10B", sam_usd="$2B", som_usd="$100M", reasoning="r"
    )
    p.competitor.run.return_value = CompetitorScan(
        competitors=[
            Competitor(name="A", positioning="p", pricing="$10", strength="s", weakness="w")
        ]
    )
    p.business_model.run.return_value = BusinessModel(
        pricing_tiers=[PricingTier(name="Pro", monthly_usd=29, target_customer="solo")],
        revenue_streams=["sub"],
        unit_economics=UnitEconomics(cac_usd=50, ltv_usd=500, gross_margin_pct=70),
    )
    p.financial.run.return_value = FinancialPlan(
        forecast=[
            YearForecast(
                year=1,
                revenue_usd=1,
                cost_of_revenue_usd=1,
                opex_usd=1,
                customers=1,
                burn_or_profit_usd=-1,
            )
        ]
    )
    p.risk.run.return_value = RiskRegister(
        risks=[Risk(title="r", description="d", likelihood="low", impact="low")]
    )
    p.pitch.run.return_value = "## Slide 1: Title"

    out = p.run(sample_idea)

    assert set(out) == {
        "strategy",
        "market",
        "competitors",
        "business_model",
        "financials",
        "risks",
        "pitch",
    }
    p.strategist.run.assert_called_once_with(sample_idea)
    p.pitch.run.assert_called_once()
