import logging

import pandas as pd
import psycopg

from database.connection import get_connection
from database.schema import init_schema

logger = logging.getLogger(__name__)

COLUMNS = [
    "metric_id",
    "metric_type",
    "datetime_utc",
    "value",
    "unit",
    "geo_limit",
]

REQUIRED_COLUMNS = [
    "metric_id",
    "metric_type",
    "datetime_utc",
    "value",
    "unit",
]

UPSERT_SQL = """
             INSERT INTO energy_prices (metric_id,
                                        metric_type,
                                        datetime_utc,
                                        value,
                                        unit,
                                        geo_limit)
             VALUES (%(metric_id)s,
                     %(metric_type)s,
                     %(datetime_utc)s,
                     %(value)s,
                     %(unit)s,
                     %(geo_limit)s)
             ON CONFLICT ON CONSTRAINT uq_energy_prices_metric_datetime
                 DO UPDATE SET metric_type = EXCLUDED.metric_type,
                               value       = EXCLUDED.value,
                               unit        = EXCLUDED.unit,
                               geo_limit   = EXCLUDED.geo_limit; \
             """


def prepare_records(df: pd.DataFrame) -> list[dict]:
    """Cleans the DataFrame and prepares it as a list of dictionaries for SQL"""

    # 1. Renaming datetime so it matches with Postgres' table
    clean_df = df.rename(columns={"datetime": "datetime_utc"})

    # 2. Drop rows missing any NOT NULL column
    initial_rows = len(clean_df)
    clean_df = clean_df.dropna(subset=REQUIRED_COLUMNS)
    skipped = initial_rows - len(clean_df)
    if skipped > 0:
        logger.warning(f"Warning: skipped {skipped} incomplete rows.")

    # 3. Select target columns and replace remaining with None for SQL
    clean_df = clean_df[COLUMNS]
    clean_df = clean_df.astype(object).where(pd.notna(clean_df), None)
    return clean_df.to_dict(orient="records")


def upsert_records(conn: psycopg.Connection, records: list[dict]) -> int:
    with conn.cursor() as cur:
        cur.executemany(UPSERT_SQL, records)
    return len(records)


def load_data(df: pd.DataFrame) -> int:
    """Persist DataFrame records to PostgreSQL and return the number of processed rows."""
    if df.empty:
        logger.warning("No rows to load: DataFrame is empty.")
        return 0

    records = prepare_records(df)
    if not records:
        logger.info("No valid rows to load after filtering.")
        return 0

    with get_connection() as conn:
        init_schema(conn)
        return upsert_records(conn, records)
