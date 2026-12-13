"""Structured outputs of the six agents."""
from typing import List, Literal

from pydantic import BaseModel, Field


class Validation(BaseModel):
    summary: str
    problem_statement: str
    target_audience: List[str]
    feasibility_score: int = Field(description="1 to 10")
    feasibility_reasoning: str
    improvements: List[str]


class Market(BaseModel):
    trends: List[str]
    tam: str = Field(description="Total addressable market with the assumption behind it")
    sam: str
    som: str
    customer_needs: List[str]
    opportunities: List[str]


class Competitor(BaseModel):
    name: str
    type: Literal["Direct", "Indirect"]
    features: str
    strengths: str
    weaknesses: str


class Competition(BaseModel):
    competitors: List[Competitor]
    differentiation: List[str]


class Business(BaseModel):
    business_model: str
    revenue_streams: List[str]
    pricing_strategy: str
    acquisition_channels: List[str]


class CostItem(BaseModel):
    item: str
    usd: float = Field(ge=0)


class Assumptions(BaseModel):
    """The agent gives assumptions only; Python does the arithmetic."""
    startup_costs: List[CostItem]
    monthly_fixed_costs: List[CostItem]
    price_per_customer_month: float = Field(ge=0)
    variable_cost_per_customer_month: float = Field(ge=0)
    new_customers_first_month: float = Field(ge=0)
    monthly_growth_percent: float = Field(ge=0, description="Growth of new customers")
    monthly_churn_percent: float = Field(ge=0)


class Pitch(BaseModel):
    executive_summary: str
    value_proposition: str
    business_strategy: str
    go_to_market_plan: List[str]
    funding_recommendation: str
    pitch_deck: List[str] = Field(description="One line per slide: title: content")
