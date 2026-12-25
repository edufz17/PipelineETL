from datetime import date, datetime

from pydantic import BaseModel


class PriceItem(BaseModel):
    """Single electricity price observation."""

    id: int
    metric_id: str
    metric_type: str
    datetime_utc: datetime
    value: float
    unit: str
    geo_limit: str | None


class PriceListResponse(BaseModel):
    """Paginated list of electricity prices."""

    items: list[PriceItem]
    total: int
    limit: int
    offset: int


class PriceExtreme(BaseModel):
    """Timestamp and value for a minimum or maximum price point."""

    datetime_utc: datetime
    value: float


class PriceSummaryResponse(BaseModel):
    """Aggregated SQL statistics for a queried price range."""

    metric_id: str | None
    start_date: date | None
    end_date: date | None
    count: int
    avg_price: float | None
    min_price: PriceExtreme | None
    max_price: PriceExtreme | None