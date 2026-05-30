from startup_cofounder.agents.business_model import BusinessModelAgent
from startup_cofounder.agents.competitor import CompetitorAgent
from startup_cofounder.agents.financial import FinancialAgent
from startup_cofounder.agents.market_research import MarketResearchAgent
from startup_cofounder.agents.pitch_deck import PitchDeckAgent
from startup_cofounder.agents.risk import RiskAgent
from startup_cofounder.agents.strategist import StrategistAgent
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


def _make_strategy() -> StartupStrategy:
    return StartupStrategy(
        vision="v", target_customer="t", value_proposition="vp", go_to_market="gtm"
    )


def _make_market() -> MarketSize:
    return MarketSize(tam_usd="$10B", sam_usd="$2B", som_usd="$200M", reasoning="r")


def _make_competitors() -> CompetitorScan:
    return CompetitorScan(
        competitors=[
            Competitor(name="X", positioning="p", pricing="$10/mo", strength="s", weakness="w")
        ]
    )


def _make_business_model() -> BusinessModel:
    return BusinessModel(
        pricing_tiers=[PricingTier(name="Pro", monthly_usd=29.0, target_customer="solo")],
        revenue_streams=["subscription"],
        unit_economics=UnitEconomics(cac_usd=50, ltv_usd=500, gross_margin_pct=70),
    )


def _make_financials() -> FinancialPlan:
    return FinancialPlan(
        forecast=[
            YearForecast(
                year=1,
                revenue_usd=100000,
                cost_of_revenue_usd=20000,
                opex_usd=200000,
                customers=300,
                burn_or_profit_usd=-120000,
            )
        ],
        assumptions=["growth"],
    )


def _make_risks() -> RiskRegister:
    return RiskRegister(
        risks=[Risk(title="r1", description="d", likelihood="medium", impact="high")]
    )


def test_strategist_returns_strategy(mock_gemini, sample_idea):
    s = _make_strategy()
    mock_gemini.set_structured(s)
    assert StrategistAgent().run(sample_idea) == s


def test_market_research_returns_size(mock_gemini, sample_idea):
    m = _make_market()
    mock_gemini.set_structured(m)
    out = MarketResearchAgent().run(sample_idea, _make_strategy())
    assert out.tam_usd == "$10B"


def test_competitor_returns_scan(mock_gemini, sample_idea):
    mock_gemini.set_structured(_make_competitors())
    out = CompetitorAgent().run(sample_idea, _make_strategy())
    assert out.competitors[0].name == "X"


def test_business_model_returns_model(mock_gemini, sample_idea):
    mock_gemini.set_structured(_make_business_model())
    out = BusinessModelAgent().run(sample_idea, _make_strategy(), _make_market())
    assert out.unit_economics.cac_usd == 50


def test_financial_returns_plan(mock_gemini, sample_idea):
    mock_gemini.set_structured(_make_financials())
    out = FinancialAgent().run(
        sample_idea, _make_strategy(), _make_market(), _make_business_model()
    )
    assert out.forecast[0].year == 1


def test_risk_returns_register(mock_gemini, sample_idea):
    mock_gemini.set_structured(_make_risks())
    out = RiskAgent().run(sample_idea, _make_strategy(), _make_market(), _make_competitors())
    assert out.risks[0].likelihood == "medium"


def test_pitch_returns_markdown(mock_gemini, sample_idea):
    mock_gemini.set_text("## Slide 1: Title")
    out = PitchDeckAgent().run(
        sample_idea,
        _make_strategy(),
        _make_market(),
        _make_competitors(),
        _make_business_model(),
        _make_financials(),
        _make_risks(),
    )
    assert out.startswith("## Slide 1")
