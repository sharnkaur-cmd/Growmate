
"""Validation model for actual GrowMate campaign results."""

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class CampaignResult(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    campaign_id: str = Field(min_length=1, max_length=150)
    spend: float = Field(ge=0, le=100_000_000)
    impressions: int = Field(ge=0, le=1_000_000_000)
    reach: int = Field(ge=0, le=1_000_000_000)
    clicks: int = Field(ge=0, le=1_000_000_000)
    conversions: int = Field(ge=0, le=1_000_000_000)
    revenue: float = Field(ge=0, le=100_000_000)

    @field_validator("campaign_id")
    @classmethod
    def validate_campaign_id(cls, value: str) -> str:
        if not value:
            raise ValueError("Please select a campaign.")
        return value

    @model_validator(mode="after")
    def validate_metrics(self):
        if self.reach > self.impressions:
            raise ValueError("Reach cannot exceed impressions.")

        if self.clicks > self.impressions:
            raise ValueError("Clicks cannot exceed impressions.")

        return self
