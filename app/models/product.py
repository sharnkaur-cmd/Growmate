
"""Validation model for GrowMate products and services."""

from pydantic import BaseModel, ConfigDict, Field, field_validator


class Product(BaseModel):
    """Validated product or service information."""

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    name: str = Field(min_length=2, max_length=100)
    category: str = Field(min_length=2, max_length=60)
    description: str = Field(default="", max_length=500)

    selling_price: float = Field(gt=0, le=100_000_000)
    cost_price: float = Field(ge=0, le=100_000_000)

    @field_validator("name", "category")
    @classmethod
    def reject_blank_values(cls, value: str) -> str:
        """Reject fields containing only whitespace."""
        if not value:
            raise ValueError("This field cannot be blank.")
        return value
