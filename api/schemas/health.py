from typing import Literal

from pydantic import BaseModel


class HealthResponse(BaseModel):
    """Response schema for the healthcheck endpoint."""

    status: Literal["ok", "degraded"]
    database: Literal["connected", "un  reachable"]