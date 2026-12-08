
"""Validation model for GrowMate margin-safe offers."""

from pydantic import BaseModel, ConfigDict, Field


class OfferRequest(BaseModel):
    """Validated discount offer request."""

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    product_id: str = Field(min_length=1, max_length=150)
    discount_percent: float = Field(ge=0, lt=100)
    minimum_profit_margin: float = Field(ge=0, lt=100)
