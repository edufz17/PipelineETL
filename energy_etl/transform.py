import logging
from typing import Any

import pandas as pd

from energy_etl.config import PRICE_UNIT
from energy_etl.params import QueryParams

logger = logging.getLogger(__name__)


def transform_data(
        raw_json: dict[str, Any],
        params: QueryParams,
) -> pd.DataFrame:
    """Transform raw REE JSON payload into a normalized UTC pandas DataFrame."""
    records = []

    included_data = raw_json.get("included", [])
    for item in included_data:
        metric_type = item.get("type")
        metric_id = item.get("id")

        attributes = item.get("attributes", {})
        for value in attributes.get("values", []):
            records.append(
                {
                    "metric_id": metric_id,
                    "metric_type": metric_type,
                    "datetime": value.get("datetime"),
                    "value": value.get("value"),
                    "unit": PRICE_UNIT,
                    "geo_limit": params.geo_limit,
                }
            )
    df = pd.DataFrame(records)
    if df.empty:
        logger.warning("DataFrame is empty. No records to transform.")
        return df

    df["datetime"] = pd.to_datetime(df["datetime"], errors="coerce", utc=True)
    df["value"] = pd.to_numeric(df["value"], errors="coerce") / 1000

    df = df.sort_values(by=["metric_id", "datetime"]).reset_index(drop=True)
    return df
