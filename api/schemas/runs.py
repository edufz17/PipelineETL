from datetime import datetime
from typing import Literal

from pydantic import BaseModel


class EtlRunItem(BaseModel):
    """Audit record for a single ETL pipeline execution."""

    id: int
    started_at: datetime
    finished_at: datetime | None
    duration_seconds: float | None
    rows_processed: int
    status: Literal["running", "success", "failed"]
    error_message: str | None


class EtlRunListResponse(BaseModel):
    """Paginated list of ETL execution audit records."""

    items: list[EtlRunItem]
    total: int
    limit: int
    offset: int