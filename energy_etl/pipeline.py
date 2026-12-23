import logging

import pandas as pd

from database.connection import get_connection
from database.schema import init_schema
from energy_etl.extract import extract_data
from energy_etl.load import prepare_records, upsert_records
from energy_etl.params import QueryParams
from energy_etl.transform import transform_data

logger = logging.getLogger(__name__)

FINISH_RUN_SQL = """
                 UPDATE etl_runs
                 SET status           = %s,
                     rows_processed   = %s,
                     error_message    = %s,
                     finished_at      = statement_timestamp(),
                     duration_seconds = EXTRACT(EPOCH FROM statement_timestamp() - started_at)
                 WHERE id = %s \
                 """


def _register_run() -> int:
    """Create schema if needed and insert a new 'running' audit record."""
    with get_connection() as conn:
        with conn.transaction():
            init_schema(conn)
            row = conn.execute("INSERT INTO etl_runs DEFAULT VALUES RETURNING id").fetchone()
            if row is None:
                raise RuntimeError("Could not register the pipeline run.")
            return row[0]


def _mark_run_failed(run_id: int, error: Exception) -> None:
    """Record a failed run using a fresh short-lived database connection."""
    try:
        with get_connection() as audit_conn:
            with audit_conn.transaction():
                audit_conn.execute(FINISH_RUN_SQL, ("failed", 0, str(error), run_id))
    except Exception as audit_error:
        error.add_note(f"Could not update audit for run {run_id}: {audit_error}")


def run_pipeline(params: QueryParams) -> pd.DataFrame | None:
    """Execute the full ETL flow and persist execution audit metrics."""
    run_id = _register_run()

    try:
        logger.info("Extracting data from %s to %s...", params.start_date, params.end_date)
        raw_json = extract_data(params=params)
        df = transform_data(raw_json=raw_json, params=params) if raw_json else None
        records = prepare_records(df) if df is not None and not df.empty else []

        with get_connection() as conn:
            with conn.transaction():
                loaded_rows = upsert_records(conn, records) if records else 0
                conn.execute(FINISH_RUN_SQL, ("success", loaded_rows, None, run_id))
    except Exception as error:
        _mark_run_failed(run_id, error)
        raise

    logger.info("Pipeline run %s finished: %s rows upserted.", run_id, loaded_rows)
    return df
