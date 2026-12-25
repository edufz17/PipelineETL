from datetime import date
from typing import Literal

from pydantic import BaseModel, model_validator


class PipelineRunRequest(BaseModel):
    """Validated payload to trigger an on-demand ETL run."""

    start_date: date
    end_date: date
    time_trunc: Literal["hour", "day", "month", "year"] = "hour"

    @model_validator(mode="after")
    def validate_date_range(self) -> "PipelineRunRequest":
        if self.end_date < self.start_date:
            raise ValueError("End date cannot be before start date.")
        return self


class PipelineRunAccepted(BaseModel):
    """Response returned when an ETL job is queued in the background."""

    status: Literal["accepted"] = "accepted"
    message: str
    start_date: date
    end_date: date
    time_trunc: str