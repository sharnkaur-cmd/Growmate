
"""Validation model for recorded campaign experiment results."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ExperimentResult(BaseModel):
    """Actual performance recorded for one experiment variation."""

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    experiment_id: str = Field(min_length=1, max_length=150)
    variant: Literal["A", "B"]

    clicks: int = Field(default=0, ge=0, le=1_000_000_000, strict=True)
    conversions: int = Field(
        default=0,
        ge=0,
        le=1_000_000_000,
        strict=True,
    )
    revenue: float = Field(
        default=0,
        ge=0,
        le=1_000_000_000_000,
        allow_inf_nan=False,
    )
    engagement: int = Field(
        default=0,
        ge=0,
        le=1_000_000_000,
        strict=True,
    )

    @field_validator("revenue", mode="before")
    @classmethod
    def validate_revenue(cls, value):
        """Reject booleans and non-numeric revenue values."""
        if isinstance(value, bool):
            raise ValueError("Revenue must be a valid number.")
        return value
