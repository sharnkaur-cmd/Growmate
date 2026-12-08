
"""Data model for a business growth plan."""

from typing import Optional

from pydantic import BaseModel, Field


class BusinessModel(BaseModel):
    """Store a business's model, customers, pricing and growth goals."""

    business_name: str = Field(min_length=1, max_length=150)
    business_model: str = Field(min_length=1, max_length=50)
    description: str = Field(min_length=1, max_length=2000)

    target_customers: str = Field(min_length=1, max_length=2000)
    customer_problem: Optional[str] = Field(default=None, max_length=2000)
    value_proposition: str = Field(min_length=1, max_length=2000)

    pricing_strategy: str = Field(min_length=1, max_length=50)
    average_price: Optional[float] = Field(default=None, ge=0)
    revenue_streams: Optional[str] = Field(default=None, max_length=2000)

    growth_goals: Optional[str] = Field(default=None, max_length=2000)
