
"""Validation model for Campaign Experiment Lab."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class Experiment(BaseModel):
    """Validate an A/B marketing experiment."""

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    experiment_name: str = Field(min_length=2, max_length=100)
    campaign_id: str = Field(min_length=1, max_length=150)

    hypothesis: str = Field(min_length=5, max_length=500)

    variable_to_test: Literal[
        "Caption",
        "Image",
        "Offer",
        "Audience",
        "Call to Action",
        "Posting Time",
    ]

    variant_a: str = Field(min_length=2, max_length=500)
    variant_b: str = Field(min_length=2, max_length=500)

    success_metric: Literal[
        "Clicks",
        "Conversions",
        "Revenue",
        "Engagement",
    ]

    duration_days: int = Field(ge=1, le=90)

    @field_validator(
        "experiment_name",
        "campaign_id",
        "hypothesis",
        "variant_a",
        "variant_b",
    )
    @classmethod
    def reject_blank_values(cls, value: str) -> str:
        if not value:
            raise ValueError("This field cannot be blank.")

        return value
