"""Schemas for startup_cofounder structured outputs."""

from __future__ import annotations

from pydantic import BaseModel, Field


class StartupStrategy(BaseModel):
    vision: str
    target_customer: str
    value_proposition: str
    go_to_market: str


class MarketSize(BaseModel):
    tam_usd: str
    sam_usd: str
    som_usd: str
    reasoning: str


class Competitor(BaseModel):
    name: str
    positioning: str
    pricing: str
    strength: str
    weakness: str


class CompetitorScan(BaseModel):
    competitors: list[Competitor]


class PricingTier(BaseModel):
    name: str
    monthly_usd: float
    target_customer: str


class UnitEconomics(BaseModel):
    cac_usd: float
    ltv_usd: float
    gross_margin_pct: float


class BusinessModel(BaseModel):
    pricing_tiers: list[PricingTier]
    revenue_streams: list[str]
    unit_economics: UnitEconomics


class YearForecast(BaseModel):
    year: int
    revenue_usd: float
    cost_of_revenue_usd: float
    opex_usd: float
    customers: int
    burn_or_profit_usd: float


class FinancialPlan(BaseModel):
    forecast: list[YearForecast]
    assumptions: list[str] = Field(default_factory=list)


class Risk(BaseModel):
    title: str
    description: str
    likelihood: str = Field(description="low | medium | high")
    impact: str = Field(description="low | medium | high")


class RiskRegister(BaseModel):
    risks: list[Risk]
